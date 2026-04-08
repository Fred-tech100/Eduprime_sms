"""EduPrime SMS - Attendance Views | Developer: ElgonNova Tech Solutions"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from django.db.models import Count, Q
from apps.schools.views import school_required
from .models import AttendanceRecord, TeacherAttendance
from apps.academics.models import Student, Stream, Teacher
import json


@login_required
@school_required
def attendance_dashboard(request):
    school = request.current_school
    today = timezone.now().date()
    streams = Stream.objects.filter(school=school, is_active=True).select_related('class_level')
    total_students = Student.objects.filter(school=school, is_active=True).count()
    present_today = AttendanceRecord.objects.filter(school=school, date=today, status='present', period__isnull=True).count()
    absent_today = AttendanceRecord.objects.filter(school=school, date=today, status='absent', period__isnull=True).count()
    attendance_rate = round(present_today/total_students*100, 1) if total_students else 0

    # Weekly trend for chart
    from datetime import timedelta
    week_labels, week_data = [], []
    for i in range(10, -1, -1):
        d = today - timedelta(days=i)
        if d.weekday() < 5:  # Mon-Fri only
            cnt = AttendanceRecord.objects.filter(school=school, date=d, status='present', period__isnull=True).count()
            week_labels.append(d.strftime('%a %d'))
            week_data.append(round(cnt/total_students*100, 1) if total_students else 0)

    return render(request, 'attendance/dashboard.html', {
        'page_title': 'Attendance',
        'streams': streams,
        'total_students': total_students,
        'present_today': present_today,
        'absent_today': absent_today,
        'attendance_rate': attendance_rate,
        'today': today,
        'chart_labels': json.dumps(week_labels),
        'chart_data': json.dumps(week_data),
    })


@login_required
@school_required
def mark_attendance(request, stream_id):
    school = request.current_school
    stream = get_object_or_404(Stream, pk=stream_id, school=school)
    date_str = request.GET.get('date', timezone.now().date().isoformat())
    try:
        from datetime import date
        att_date = date.fromisoformat(date_str)
    except ValueError:
        att_date = timezone.now().date()

    students = Student.objects.filter(stream=stream, is_active=True).select_related('user')
    existing = {
        r.student_id: r for r in AttendanceRecord.objects.filter(stream=stream, date=att_date, period__isnull=True)
    }

    if request.method == 'POST':
        saved = 0
        for student in students:
            status_key = f"status_{student.pk}"
            reason_key = f"reason_{student.pk}"
            status = request.POST.get(status_key, 'present')
            reason = request.POST.get(reason_key, '')
            AttendanceRecord.objects.update_or_create(
                student=student, date=att_date, period=None,
                defaults={
                    'school': school, 'stream': stream,
                    'status': status, 'reason': reason,
                    'marked_by': request.user,
                }
            )
            saved += 1
        messages.success(request, f'Attendance marked for {saved} students.')
        return redirect('attendance:dashboard')

    return render(request, 'attendance/mark_attendance.html', {
        'stream': stream, 'students': students, 'existing': existing,
        'att_date': att_date, 'page_title': f'Mark Attendance — {stream}',
    })


@login_required
@school_required
def attendance_report(request):
    school = request.current_school
    stream_id = request.GET.get('stream')
    start_date = request.GET.get('start')
    end_date = request.GET.get('end')
    qs = AttendanceRecord.objects.filter(school=school)
    if stream_id:
        qs = qs.filter(stream_id=stream_id)
    if start_date:
        qs = qs.filter(date__gte=start_date)
    if end_date:
        qs = qs.filter(date__lte=end_date)
    summary = qs.values('student__user__first_name','student__user__last_name','student__admission_number').annotate(
        total=Count('id'),
        present=Count('id', filter=Q(status='present')),
        absent=Count('id', filter=Q(status='absent')),
        late=Count('id', filter=Q(status='late')),
    )
    return render(request, 'attendance/report.html', {
        'summary': summary, 'streams': Stream.objects.filter(school=school, is_active=True),
        'page_title': 'Attendance Report',
    })
