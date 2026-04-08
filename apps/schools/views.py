"""
EduPrime SMS - Schools / Dashboard Views
Developer: ElgonNova Tech Solutions
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Count, Sum, Avg, Q
from django.utils import timezone
from .models import School, AcademicYear, Term, SchoolAnnouncement, SchoolEvent
from .forms import SchoolForm, AnnouncementForm, EventForm
from apps.accounts.models import User
import json


def school_required(view_func):
    """Decorator: ensures user has an active school context"""
    from functools import wraps
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if not request.current_school and not request.user.is_super_admin:
            messages.error(request, 'No school assigned to your account.')
            return redirect('accounts:login')
        return view_func(request, *args, **kwargs)
    return wrapper


@login_required
@school_required
def dashboard(request):
    school = request.current_school
    from apps.academics.models import Student, Teacher, Stream, ExamResult
    from apps.finance.models import Payment, StudentFeeAssignment
    from apps.attendance.models import AttendanceRecord
    today = timezone.now().date()

    # Core stats
    total_students = Student.objects.filter(school=school, is_active=True).count()
    total_teachers = Teacher.objects.filter(school=school, is_active=True).count()
    total_streams = Stream.objects.filter(school=school, is_active=True).count()

    # Attendance today
    present_today = AttendanceRecord.objects.filter(
        school=school, date=today, status='present'
    ).count()
    attendance_rate = round((present_today / total_students * 100), 1) if total_students > 0 else 0

    # Finance this term
    total_expected = StudentFeeAssignment.objects.filter(
        student__school=school
    ).aggregate(t=Sum('amount_due'))['t'] or 0
    total_collected = Payment.objects.filter(
        school=school, status='completed'
    ).aggregate(t=Sum('amount'))['t'] or 0
    collection_pct = round((float(total_collected) / float(total_expected) * 100), 1) if total_expected > 0 else 0

    # Recent activity
    recent_payments = Payment.objects.filter(school=school).select_related('student__user').order_by('-created_at')[:5]
    announcements = SchoolAnnouncement.objects.filter(school=school).order_by('-is_pinned', '-created_at')[:5]
    upcoming_events = SchoolEvent.objects.filter(
        school=school, start_datetime__gte=timezone.now()
    ).order_by('start_datetime')[:5]

    context = {
        'page_title': 'Dashboard',
        'total_students': total_students,
        'total_teachers': total_teachers,
        'total_streams': total_streams,
        'present_today': present_today,
        'attendance_rate': attendance_rate,
        'total_expected': total_expected,
        'total_collected': total_collected,
        'collection_pct': collection_pct,
        'outstanding': float(total_expected) - float(total_collected),
        'recent_payments': recent_payments,
        'announcements': announcements,
        'upcoming_events': upcoming_events,
    }
    return render(request, 'dashboard/index.html', context)


@login_required
def super_admin_dashboard(request):
    if not request.user.is_super_admin:
        return redirect('schools:dashboard')
    schools = School.objects.annotate(
        student_count=Count('students', filter=Q(students__is_active=True)),
        teacher_count=Count('teachers', filter=Q(teachers__is_active=True)),
    ).order_by('-created_at')
    total_schools = schools.count()
    active_schools = schools.filter(is_active=True).count()
    context = {
        'page_title': 'Super Admin Dashboard',
        'schools': schools,
        'total_schools': total_schools,
        'active_schools': active_schools,
    }
    return render(request, 'super_admin/dashboard.html', context)


@login_required
def create_school(request):
    if not request.user.is_super_admin:
        messages.error(request, 'Permission denied.')
        return redirect('schools:dashboard')
    form = SchoolForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        school = form.save()
        messages.success(request, f'School "{school.name}" created successfully!')
        return redirect('schools:super_admin_dashboard')
    return render(request, 'super_admin/create_school.html', {'form': form, 'page_title': 'Create School'})


@login_required
@school_required
def school_settings(request):
    school = request.current_school
    form = SchoolForm(request.POST or None, request.FILES or None, instance=school)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'School settings updated!')
        return redirect('schools:settings')
    return render(request, 'schools/settings.html', {'form': form, 'page_title': 'School Settings'})


@login_required
@school_required
def announcements_list(request):
    school = request.current_school
    announcements = SchoolAnnouncement.objects.filter(school=school).select_related('created_by')
    form = AnnouncementForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        ann = form.save(commit=False)
        ann.school = school
        ann.created_by = request.user
        ann.save()
        messages.success(request, 'Announcement posted!')
        return redirect('schools:announcements')
    return render(request, 'schools/announcements.html', {
        'announcements': announcements, 'form': form, 'page_title': 'Announcements'
    })


@login_required
@school_required
def switch_school(request, school_id):
    """Super admin: switch active school context"""
    if not request.user.is_super_admin:
        return redirect('schools:dashboard')
    get_object_or_404(School, pk=school_id)
    request.session['active_school_id'] = school_id
    messages.success(request, 'Switched school context.')
    return redirect('schools:dashboard')
