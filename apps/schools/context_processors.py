"""School context processor - injects school data into all templates"""
from apps.schools.models import SchoolAnnouncement, SchoolEvent
from django.utils import timezone


def school_context(request):
    if not request.user.is_authenticated or not request.current_school:
        return {}
    school = request.current_school
    return {
        'current_school': school,
        'school_name': school.name,
        'school_logo': school.logo,
        'school_colors': {
            'primary': school.primary_color,
            'secondary': school.secondary_color,
            'accent': school.accent_color,
        },
        'current_term': school.current_term,
        'current_academic_year': school.current_academic_year,
        'pinned_announcements': SchoolAnnouncement.objects.filter(
            school=school, is_pinned=True
        ).filter(
            expires_at__gte=timezone.now()
        )[:3] if school else [],
        'upcoming_events': SchoolEvent.objects.filter(
            school=school,
            start_datetime__gte=timezone.now()
        ).order_by('start_datetime')[:5] if school else [],
    }
