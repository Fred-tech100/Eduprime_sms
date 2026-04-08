"""EduPrime SMS - Analytics Views (Chart.js data endpoints) | ElgonNova Tech Solutions"""
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Avg, Count, Sum, Q
from django.utils import timezone
from apps.schools.views import school_required


@login_required
@school_required
def analytics_dashboard(request):
    return render(request, 'analytics/dashboard.html', {'page_title': 'Analytics & Insights'})


@login_required
@school_required
def api_academic_performance(request):
    school = request.current_school
    from apps.academics.models import ExamResult, Subject, Exam
    exam_id = request.GET.get('exam_id')
    results = ExamResult.objects.filter(student__school=school)
    if exam_id:
        results = results.filter(exam_id=exam_id)
    by_subject = results.values('subject__name').annotate(avg=Avg('marks')).order_by('-avg')
    return JsonResponse({
        'labels': [r['subject__name'] for r in by_subject],
        'data': [round(float(r['avg']), 1) for r in by_subject],
    })


@login_required
@school_required
def api_fee_collection(request):
    school = request.current_school
    from apps.finance.models import Payment, StudentFeeAssignment
    from apps.academics.models import ClassLevel
    class_data = []
    for cl in ClassLevel.objects.filter(school=school, is_active=True):
        expected = StudentFeeAssignment.objects.filter(
            student__school=school, student__stream__class_level=cl
        ).aggregate(t=Sum('amount_due'))['t'] or 0
        collected = Payment.objects.filter(
            school=school, student__stream__class_level=cl, status='completed'
        ).aggregate(t=Sum('amount'))['t'] or 0
        class_data.append({'name': cl.name, 'expected': float(expected), 'collected': float(collected)})
    return JsonResponse({
        'labels': [d['name'] for d in class_data],
        'collected': [d['collected'] for d in class_data],
        'expected': [d['expected'] for d in class_data],
    })


@login_required
@school_required
def api_attendance_trend(request):
    school = request.current_school
    from apps.attendance.models import AttendanceRecord
    from apps.academics.models import Student
    from datetime import timedelta
    today = timezone.now().date()
    total = Student.objects.filter(school=school, is_active=True).count()
    labels, data = [], []
    for i in range(13, -1, -1):
        d = today - timedelta(days=i)
        if d.weekday() < 5:
            cnt = AttendanceRecord.objects.filter(school=school, date=d, status='present', period__isnull=True).count()
            labels.append(d.strftime('%d %b'))
            data.append(round(cnt/total*100, 1) if total else 0)
    return JsonResponse({'labels': labels, 'data': data})


@login_required
@school_required
def api_division_distribution(request):
    school = request.current_school
    from apps.academics.models import ReportCard
    term_id = request.GET.get('term_id')
    rc = ReportCard.objects.filter(student__school=school)
    if term_id:
        rc = rc.filter(term_id=term_id)
    dist = rc.values('division').annotate(count=Count('id'))
    labels = [d['division'] or 'N/A' for d in dist]
    counts = [d['count'] for d in dist]
    return JsonResponse({'labels': labels, 'data': counts})


@login_required
@school_required
def api_top_students(request):
    school = request.current_school
    from apps.academics.models import ReportCard
    top = ReportCard.objects.filter(
        student__school=school, is_published=True
    ).select_related('student__user','student__stream__class_level').order_by('position_in_class')[:10]
    return JsonResponse({'students': [
        {
            'name': rc.student.full_name,
            'class': str(rc.student.stream),
            'average': float(rc.average_marks or 0),
            'position': rc.position_in_class,
            'division': rc.division,
        } for rc in top
    ]})


@login_required
@school_required
def api_system_overview(request):
    school = request.current_school
    from apps.academics.models import Student, Teacher, Stream
    from apps.finance.models import Payment, StudentFeeAssignment
    from apps.attendance.models import AttendanceRecord
    today = timezone.now().date()
    total_s = Student.objects.filter(school=school, is_active=True).count()
    present = AttendanceRecord.objects.filter(school=school, date=today, status='present', period__isnull=True).count()
    collected = Payment.objects.filter(school=school, status='completed').aggregate(t=Sum('amount'))['t'] or 0
    expected = StudentFeeAssignment.objects.filter(student__school=school).aggregate(t=Sum('amount_due'))['t'] or 0
    return JsonResponse({
        'students': total_s,
        'teachers': Teacher.objects.filter(school=school, is_active=True).count(),
        'streams': Stream.objects.filter(school=school, is_active=True).count(),
        'attendance_rate': round(present/total_s*100, 1) if total_s else 0,
        'fee_collection_pct': round(float(collected)/float(expected)*100, 1) if expected else 0,
    })
