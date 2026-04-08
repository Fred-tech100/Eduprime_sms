"""
EduPrime SMS - Health Management Views
Developer: ElgonNova Tech Solutions
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from django.utils import timezone
from apps.schools.views import school_required
from apps.academics.models import Student
from .models import HealthRecord, SickBayLog, Vaccination
from .forms import HealthRecordForm, SickBayLogForm, VaccinationForm


@login_required
@school_required
def health_dashboard(request):
    school = request.current_school
    today = timezone.now().date()
    total_students = Student.objects.filter(school=school, is_active=True).count()
    records_count = HealthRecord.objects.filter(student__school=school).count()
    sick_today = SickBayLog.objects.filter(student__school=school, visit_date__date=today).count()
    sent_home_today = SickBayLog.objects.filter(student__school=school, visit_date__date=today, outcome='sent_home').count()
    referred_today = SickBayLog.objects.filter(student__school=school, visit_date__date=today, outcome='referred').count()
    missing_records = total_students - records_count
    recent_visits = SickBayLog.objects.filter(student__school=school).select_related('student__user').order_by('-visit_date')[:10]
    follow_ups = SickBayLog.objects.filter(student__school=school, follow_up_required=True, outcome__in=['sent_home','admitted']).select_related('student__user').order_by('-visit_date')[:5]
    context = {
        'page_title': 'Health Management',
        'total_students': total_students,
        'records_count': records_count,
        'missing_records': missing_records,
        'sick_today': sick_today,
        'sent_home_today': sent_home_today,
        'referred_today': referred_today,
        'recent_visits': recent_visits,
        'follow_ups': follow_ups,
        'today': today,
    }
    return render(request, 'health/dashboard.html', context)


@login_required
@school_required
def sick_bay_log(request):
    school = request.current_school
    form = SickBayLogForm(school, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        log = form.save(commit=False)
        log.school = school
        log.save()
        if log.parent_notified:
            try:
                from apps.messaging.utils import send_attendance_alert
                # Notify parent about sick bay visit
            except Exception:
                pass
        messages.success(request, f'Sick bay visit recorded for {log.student.full_name}.')
        return redirect('health:sick_bay_log')
    logs = SickBayLog.objects.filter(student__school=school).select_related('student__user').order_by('-visit_date')
    # Filters
    date_filter = request.GET.get('date')
    outcome_filter = request.GET.get('outcome')
    if date_filter:
        logs = logs.filter(visit_date__date=date_filter)
    if outcome_filter:
        logs = logs.filter(outcome=outcome_filter)
    context = {
        'page_title': 'Sick Bay Log',
        'form': form,
        'logs': logs,
        'today': timezone.now().date(),
    }
    return render(request, 'health/sick_bay_log.html', context)


@login_required
@school_required
def student_health_record(request, student_id):
    school = request.current_school
    student = get_object_or_404(Student, pk=student_id, school=school)
    record, created = HealthRecord.objects.get_or_create(student=student)
    form = HealthRecordForm(request.POST or None, instance=record)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'Health record updated for {student.full_name}.')
        return redirect('health:student_record', student_id=student.pk)
    vaccinations = Vaccination.objects.filter(student=student).order_by('-date_given')
    sick_history = SickBayLog.objects.filter(student=student).order_by('-visit_date')[:10]
    vac_form = VaccinationForm(request.POST if request.POST.get('action') == 'add_vaccination' else None)
    if request.method == 'POST' and request.POST.get('action') == 'add_vaccination' and vac_form.is_valid():
        vac = vac_form.save(commit=False)
        vac.student = student
        vac.save()
        messages.success(request, 'Vaccination record added.')
        return redirect('health:student_record', student_id=student.pk)
    context = {
        'page_title': f'{student.full_name} — Health Record',
        'student': student,
        'record': record,
        'form': form,
        'vaccinations': vaccinations,
        'sick_history': sick_history,
        'vac_form': vac_form,
        'created': created,
    }
    return render(request, 'health/student_record.html', context)


@login_required
@school_required
def health_records_list(request):
    school = request.current_school
    students = Student.objects.filter(school=school, is_active=True).select_related('user','stream__class_level')
    has_record_ids = HealthRecord.objects.filter(student__school=school).values_list('student_id', flat=True)
    search = request.GET.get('q', '').strip()
    if search:
        students = students.filter(Q(user__first_name__icontains=search) | Q(user__last_name__icontains=search) | Q(admission_number__icontains=search))
    context = {
        'page_title': 'Health Records',
        'students': students,
        'has_record_ids': list(has_record_ids),
        'search': search,
        'total': students.count(),
        'with_records': len(has_record_ids),
    }
    return render(request, 'health/records_list.html', context)