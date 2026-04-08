"""
EduPrime SMS - Academics Views
Students, Teachers, Exams, Results management
Developer: ElgonNova Tech Solutions
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg, Count, Q
from django.http import JsonResponse
from apps.schools.views import school_required
from .models import (Student, Teacher, Stream, ClassLevel, Subject,
                     Exam, ExamResult, ReportCard, Timetable, TeacherSubjectAllocation)
from .forms import (StudentForm, TeacherForm, StreamForm, SubjectForm,
                    ExamForm, ExamResultForm, BulkResultUploadForm)


@login_required
@school_required
def students_list(request):
    school = request.current_school
    qs = Student.objects.filter(school=school, is_active=True).select_related(
        'user', 'stream__class_level'
    )
    stream_filter = request.GET.get('stream')
    search = request.GET.get('q', '').strip()
    if stream_filter:
        qs = qs.filter(stream_id=stream_filter)
    if search:
        qs = qs.filter(
            Q(user__first_name__icontains=search) |
            Q(user__last_name__icontains=search) |
            Q(admission_number__icontains=search)
        )
    streams = Stream.objects.filter(school=school, is_active=True).select_related('class_level')
    return render(request, 'academics/students_list.html', {
        'students': qs, 'streams': streams,
        'stream_filter': stream_filter, 'search': search,
        'page_title': 'Students', 'total': qs.count(),
    })


@login_required
@school_required
def student_detail(request, pk):
    school = request.current_school
    student = get_object_or_404(Student, pk=pk, school=school)
    results = ExamResult.objects.filter(student=student).select_related('exam', 'subject').order_by('-exam__term__number')
    report_cards = ReportCard.objects.filter(student=student).order_by('-generated_at')
    return render(request, 'academics/student_detail.html', {
        'student': student, 'results': results, 'report_cards': report_cards,
        'page_title': f'{student.full_name} — Profile',
    })


@login_required
@school_required
def add_student(request):
    school = request.current_school
    form = StudentForm(school, request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        student = form.save(commit=False)
        student.school = school
        # Create user account for student
        from apps.accounts.models import User
        email = form.cleaned_data.get('email') or f"{form.cleaned_data['admission_number']}@{school.registration_number}.ac.ug".lower()
        user, created = User.objects.get_or_create(email=email, defaults={
            'first_name': form.cleaned_data['first_name'],
            'last_name': form.cleaned_data['last_name'],
            'role': User.STUDENT,
            'school': school,
        })
        if created:
            user.set_password(form.cleaned_data['admission_number'])
            user.save()
        student.user = user
        student.save()
        messages.success(request, f'Student {student.full_name} enrolled successfully!')
        return redirect('academics:students_list')
    return render(request, 'academics/student_form.html', {'form': form, 'page_title': 'Enrol Student'})


@login_required
@school_required
def teachers_list(request):
    school = request.current_school
    teachers = Teacher.objects.filter(school=school, is_active=True).select_related('user').prefetch_related('subjects')
    return render(request, 'academics/teachers_list.html', {
        'teachers': teachers, 'page_title': 'Teachers', 'total': teachers.count()
    })


@login_required
@school_required
def exams_list(request):
    school = request.current_school
    from apps.schools.models import Term
    if request.method == 'POST' and request.POST.get('action') == 'create_exam':
        name = request.POST.get('name')
        exam_type = request.POST.get('exam_type')
        term_id = request.POST.get('term')
        max_marks = request.POST.get('max_marks', 100)
        weight = request.POST.get('weight_percentage', 100)
        start_date = request.POST.get('start_date') or None
        end_date = request.POST.get('end_date') or None
        term = Term.objects.filter(pk=term_id, academic_year__school=school).first()
        if term and name and exam_type:
            exam = Exam.objects.create(
                school=school, name=name, exam_type=exam_type, term=term,
                max_marks=max_marks, weight_percentage=weight,
                start_date=start_date, end_date=end_date, created_by=request.user
            )
            level_ids = request.POST.getlist('class_levels')
            if level_ids:
                exam.class_levels.set(ClassLevel.objects.filter(pk__in=level_ids, school=school))
            messages.success(request, f'Exam "{name}" created successfully!')
        else:
            messages.error(request, 'Please fill in all required fields.')
        return redirect('academics:exams_list')
    exams = Exam.objects.filter(school=school).select_related('term').prefetch_related('class_levels').order_by('-term__academic_year__year', 'exam_type')
    terms = Term.objects.filter(academic_year__school=school).order_by('-academic_year__year', 'number')
    class_levels = ClassLevel.objects.filter(school=school, is_active=True)
    return render(request, 'academics/exams_list.html', {
        'exams': exams, 'terms': terms, 'class_levels': class_levels, 'page_title': 'Exams'
    })


@login_required
@school_required
def enter_results(request, exam_id):
    school = request.current_school
    exam = get_object_or_404(Exam, pk=exam_id, school=school)
    stream_id = request.GET.get('stream')
    stream = get_object_or_404(Stream, pk=stream_id, school=school) if stream_id else None
    students = Student.objects.filter(stream=stream, is_active=True) if stream else []
    subjects = Subject.objects.filter(school=school) if stream else []
    if request.method == 'POST':
        saved = 0
        for student in students:
            for subject in subjects:
                mark_key = f"mark_{student.pk}_{subject.pk}"
                mark = request.POST.get(mark_key)
                if mark:
                    try:
                        ExamResult.objects.update_or_create(
                            student=student, exam=exam, subject=subject,
                            defaults={'marks': float(mark), 'max_marks': exam.max_marks, 'entered_by': request.user}
                        )
                        saved += 1
                    except (ValueError, Exception):
                        pass
        messages.success(request, f'{saved} results saved successfully.')
        return redirect('academics:exams_list')
    return render(request, 'academics/enter_results.html', {
        'exam': exam, 'stream': stream, 'students': students, 'subjects': subjects,
        'streams': Stream.objects.filter(school=school, is_active=True),
        'page_title': f'Enter Results — {exam.name}',
    })


@login_required
@school_required
def results_view(request, exam_id):
    school = request.current_school
    exam = get_object_or_404(Exam, pk=exam_id, school=school)
    stream_id = request.GET.get('stream')
    stream = get_object_or_404(Stream, pk=stream_id, school=school) if stream_id else None
    results_qs = ExamResult.objects.filter(exam=exam).select_related('student__user', 'subject')
    if stream:
        results_qs = results_qs.filter(student__stream=stream)
    by_student = {}
    for r in results_qs:
        sid = r.student.pk
        if sid not in by_student:
            by_student[sid] = {'student': r.student, 'results': [], 'total': 0}
        by_student[sid]['results'].append(r)
        by_student[sid]['total'] += float(r.marks)
    ranked = sorted(by_student.values(), key=lambda x: x['total'], reverse=True)
    for i, item in enumerate(ranked, 1):
        item['position'] = i
    return render(request, 'academics/results_view.html', {
        'exam': exam, 'stream': stream, 'ranked': ranked,
        'streams': Stream.objects.filter(school=school),
        'page_title': f'Results — {exam.name}',
    })


@login_required
@school_required
def streams_list(request):
    school = request.current_school
    streams = Stream.objects.filter(school=school).select_related('class_level','class_teacher__user').annotate(
        student_count=Count('enrolled_students', filter=Q(enrolled_students__is_active=True))
    )
    return render(request, 'academics/streams_list.html', {'streams': streams, 'page_title': 'Classes & Streams'})


@login_required
@school_required
def subjects_list(request):
    school = request.current_school
    subjects = Subject.objects.filter(school=school).prefetch_related('class_levels','teachers')
    form = SubjectForm(school, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        s = form.save(commit=False)
        s.school = school
        s.save()
        form.save_m2m()
        messages.success(request, 'Subject added!')
        return redirect('academics:subjects_list')
    return render(request, 'academics/subjects_list.html', {'subjects': subjects, 'form': form, 'page_title': 'Subjects'})


@login_required
@school_required
def timetable_view(request):
    school = request.current_school
    stream_id = request.GET.get('stream')
    stream = get_object_or_404(Stream, pk=stream_id, school=school) if stream_id else None
    entries = Timetable.objects.filter(stream=stream).select_related('subject','teacher__user') if stream else []
    days = ['Monday','Tuesday','Wednesday','Thursday','Friday']
    grid = {day: {} for day in days}
    for e in entries:
        grid[days[e.day]][e.period_number] = e
    return render(request, 'academics/timetable.html', {
        'stream': stream, 'grid': grid, 'days': days,
        'streams': Stream.objects.filter(school=school, is_active=True),
        'page_title': 'Timetable',
    })


@login_required
@school_required
def add_teacher(request):
    from apps.accounts.models import User
    school = request.current_school
    form = TeacherForm(school, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        # Create user account
        email = form.cleaned_data['email']
        first_name = form.cleaned_data['first_name']
        last_name = form.cleaned_data['last_name']
        phone = form.cleaned_data.get('phone','')
        user, created = User.objects.get_or_create(email=email, defaults={
            'first_name': first_name, 'last_name': last_name,
            'role': User.TEACHER, 'school': school, 'phone': phone,
        })
        if created:
            user.set_password(form.cleaned_data.get('employee_id','changeme'))
            user.save()
        teacher = form.save(commit=False)
        teacher.user = user
        teacher.school = school
        teacher.is_headteacher = request.POST.get('is_headteacher') == 'on'
        teacher.is_deputy = request.POST.get('is_deputy') == 'on'
        teacher.save()
        form.save_m2m()
        messages.success(request, f'Teacher {user.get_full_name()} added successfully!')
        return redirect('academics:teachers_list')
    return render(request, 'academics/teacher_form.html', {'form': form, 'page_title': 'Add Teacher'})