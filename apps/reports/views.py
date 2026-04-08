"""EduPrime SMS - Report Card Views | Developer: ElgonNova Tech Solutions"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, Http404, JsonResponse
from django.utils import timezone
from apps.schools.views import school_required
from apps.academics.models import Student, Exam, ReportCard, Stream
from apps.schools.models import Term
import uuid


@login_required
@school_required
def report_cards_list(request):
    school = request.current_school
    report_cards = ReportCard.objects.filter(student__school=school).select_related(
        'student__user', 'student__stream__class_level', 'term'
    ).order_by('-generated_at')
    stream_id = request.GET.get('stream')
    term_id = request.GET.get('term')
    if stream_id:
        report_cards = report_cards.filter(student__stream_id=stream_id)
    if term_id:
        report_cards = report_cards.filter(term_id=term_id)
    streams = Stream.objects.filter(school=school, is_active=True)
    terms = Term.objects.filter(academic_year__school=school).order_by('-academic_year__year', 'number')
    return render(request, 'reports/list.html', {
        'report_cards': report_cards, 'streams': streams, 'terms': terms,
        'page_title': 'Report Cards',
    })


@login_required
@school_required
def generate_report_card(request, student_id):
    school = request.current_school
    student = get_object_or_404(Student, pk=student_id, school=school)
    terms = Term.objects.filter(academic_year__school=school)
    exams = Exam.objects.filter(school=school)

    if request.method == 'POST':
        term_id = request.POST.get('term')
        exam_id = request.POST.get('exam')
        class_teacher_remarks = request.POST.get('class_teacher_remarks', '')
        headteacher_remarks = request.POST.get('headteacher_remarks', '')

        term = get_object_or_404(Term, pk=term_id)
        exam = Exam.objects.filter(pk=exam_id).first()

        # Create/update report card record
        rc, created = ReportCard.objects.get_or_create(
            student=student, term=term,
            defaults={
                'report_id': f"RPT-{school.id:03d}-{uuid.uuid4().hex[:6].upper()}",
                'exam': exam,
                'generated_by': request.user,
            }
        )
        if not created:
            rc.exam = exam
            rc.generated_by = request.user

        rc.class_teacher_remarks = class_teacher_remarks
        rc.headteacher_remarks = headteacher_remarks

        # Compute summary stats
        from apps.academics.models import ExamResult
        results = ExamResult.objects.filter(student=student, exam=exam)
        if results.exists():
            total = sum(float(r.marks) for r in results)
            count = results.count()
            rc.total_marks = total
            rc.average_marks = total / count if count else 0

            # Compute division (O-Level)
            avg = float(rc.average_marks)
            if avg >= 80: rc.division = 'Div I'
            elif avg >= 65: rc.division = 'Div II'
            elif avg >= 50: rc.division = 'Div III'
            elif avg >= 40: rc.division = 'Div IV'
            else: rc.division = 'Fail/U'

            # Position in class
            if student.stream:
                classmates = ExamResult.objects.filter(
                    exam=exam, student__stream=student.stream
                ).values('student').annotate(
                    total=__import__('django.db.models', fromlist=['Sum']).Sum('marks')
                ).order_by('-total')
                student_ids = [c['student'] for c in classmates]
                try:
                    rc.position_in_class = student_ids.index(student.id) + 1
                    rc.total_students = len(student_ids)
                except ValueError:
                    rc.position_in_class = None

        rc.save()

        # Generate PDF
        try:
            from .utils import generate_report_card_pdf
            pdf_path = generate_report_card_pdf(rc)
            rc.pdf_file = pdf_path
            rc.is_published = True
            rc.save(update_fields=['pdf_file', 'is_published'])
            messages.success(request, f'Report card generated: {rc.report_id}')
        except Exception as e:
            messages.warning(request, f'Report card saved but PDF failed: {e}')

        return redirect('reports:list')

    return render(request, 'reports/generate.html', {
        'student': student, 'terms': terms, 'exams': exams,
        'page_title': f'Generate Report — {student.full_name}',
    })


@login_required
@school_required
def download_report_card(request, report_id):
    school = request.current_school
    rc = get_object_or_404(ReportCard, report_id=report_id, student__school=school)
    if rc.pdf_file:
        try:
            return FileResponse(open(rc.pdf_file.path, 'rb'), content_type='application/pdf',
                                as_attachment=True, filename=f"{rc.report_id}.pdf")
        except FileNotFoundError:
            pass
    # Re-generate if file missing
    try:
        from .utils import generate_report_card_pdf
        pdf_path = generate_report_card_pdf(rc)
        rc.pdf_file = pdf_path
        rc.save(update_fields=['pdf_file'])
        return FileResponse(open(rc.pdf_file.path, 'rb'), content_type='application/pdf',
                            as_attachment=True, filename=f"{rc.report_id}.pdf")
    except Exception as e:
        raise Http404(f"PDF generation failed: {e}")


def verify_report_card(request, report_id):
    """Public verification endpoint — no login required"""
    try:
        rc = ReportCard.objects.select_related('student__user', 'student__school', 'term').get(report_id=report_id)
        return render(request, 'reports/verify.html', {
            'report_card': rc, 'valid': True, 'page_title': 'Report Verification'
        })
    except ReportCard.DoesNotExist:
        return render(request, 'reports/verify.html', {'valid': False, 'report_id': report_id})


@login_required
@school_required
def bulk_generate(request):
    school = request.current_school
    if request.method == 'POST':
        stream_id = request.POST.get('stream')
        term_id = request.POST.get('term')
        exam_id = request.POST.get('exam')
        stream = get_object_or_404(Stream, pk=stream_id, school=school)
        term = get_object_or_404(Term, pk=term_id)
        exam = Exam.objects.filter(pk=exam_id).first()
        students = Student.objects.filter(stream=stream, is_active=True)
        generated = 0
        for student in students:
            rc, _ = ReportCard.objects.get_or_create(
                student=student, term=term,
                defaults={'report_id': f"RPT-{school.id:03d}-{uuid.uuid4().hex[:6].upper()}", 'exam': exam, 'generated_by': request.user}
            )
            try:
                from .utils import generate_report_card_pdf
                pdf_path = generate_report_card_pdf(rc)
                rc.pdf_file = pdf_path
                rc.is_published = True
                rc.save(update_fields=['pdf_file', 'is_published'])
                generated += 1
            except Exception:
                pass
        messages.success(request, f'{generated} report cards generated for {stream}.')
        return redirect('reports:list')
    streams = Stream.objects.filter(school=school, is_active=True)
    terms = Term.objects.filter(academic_year__school=school)
    exams = Exam.objects.filter(school=school)
    return render(request, 'reports/bulk_generate.html', {
        'streams': streams, 'terms': terms, 'exams': exams, 'page_title': 'Bulk Generate Reports'
    })
