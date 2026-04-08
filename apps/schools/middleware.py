"""
EduPrime SMS - Multi-Tenant School Middleware
Ensures data isolation per school for every request.
Developer: ElgonNova Tech Solutions
"""
from django.core.exceptions import PermissionDenied
from django.contrib.auth.models import AnonymousUser


class SchoolTenantMiddleware:
    """
    Attaches the current user's school to the request object.
    Enforces tenant isolation so school admins/teachers/students
    only ever access their own school's data.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if isinstance(request.user, AnonymousUser) or not request.user.is_authenticated:
            request.current_school = None
        elif request.user.is_super_admin:
            # Super admin can switch between schools via session
            from apps.schools.models import School
            school_id = request.session.get('active_school_id')
            if school_id:
                try:
                    request.current_school = School.objects.get(pk=school_id)
                except School.DoesNotExist:
                    request.current_school = None
            else:
                request.current_school = None
        else:
            request.current_school = request.user.school

        response = self.get_response(request)
        return response
