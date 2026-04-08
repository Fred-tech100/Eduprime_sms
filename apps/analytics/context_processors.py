"""Analytics context - injects quick stats into all dashboard templates"""


def analytics_context(request):
    if not request.user.is_authenticated or not hasattr(request, 'current_school') or not request.current_school:
        return {}
    try:
        from apps.academics.models import Student, Teacher
        from apps.attendance.models import AttendanceRecord
        from django.utils import timezone
        school = request.current_school
        today = timezone.now().date()
        total_students = Student.objects.filter(school=school, is_active=True).count()
        total_teachers = Teacher.objects.filter(school=school, is_active=True).count()
        present_today = AttendanceRecord.objects.filter(
            school=school, date=today, status='present'
        ).count()
        attendance_rate = round((present_today / total_students * 100), 1) if total_students > 0 else 0
        return {
            'quick_stats': {
                'total_students': total_students,
                'total_teachers': total_teachers,
                'attendance_rate': attendance_rate,
                'present_today': present_today,
            }
        }
    except Exception:
        return {}
