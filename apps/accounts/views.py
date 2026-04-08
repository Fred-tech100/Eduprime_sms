"""
EduPrime SMS - Accounts Views
Login, logout, profile management, password reset
Developer: ElgonNova Tech Solutions
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.utils import timezone
from .models import User, UserProfile
from .forms import LoginForm, ProfileForm, ChangePasswordForm


def login_view(request):
    if request.user.is_authenticated:
        return redirect('schools:dashboard')
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        email = form.cleaned_data['email']
        password = form.cleaned_data['password']
        user = authenticate(request, email=email, password=password)
        if user and user.is_active:
            login(request, user)
            user.last_login_ip = request.META.get('REMOTE_ADDR')
            user.save(update_fields=['last_login_ip'])
            messages.success(request, f'Welcome back, {user.get_short_name()}!')
            next_url = request.GET.get('next', 'schools:dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid email or password. Please try again.')
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('accounts:login')


@login_required
def profile_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, request.FILES or None, instance=profile)
    if request.method == 'POST' and form.is_valid():
        form.save()
        request.user.first_name = request.POST.get('first_name', request.user.first_name)
        request.user.last_name = request.POST.get('last_name', request.user.last_name)
        request.user.phone = request.POST.get('phone', request.user.phone)
        request.user.save(update_fields=['first_name', 'last_name', 'phone'])
        messages.success(request, 'Profile updated successfully.')
        return redirect('accounts:profile')
    return render(request, 'accounts/profile.html', {'form': form, 'profile': profile})


@login_required
def change_password_view(request):
    form = ChangePasswordForm(request.user, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Password changed successfully. Please log in again.')
        return redirect('accounts:login')
    return render(request, 'accounts/change_password.html', {'form': form})


@login_required
@require_POST
def toggle_theme(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    new_theme = 'dark' if profile.theme_preference == 'light' else 'light'
    profile.theme_preference = new_theme
    profile.save(update_fields=['theme_preference'])
    return JsonResponse({'theme': new_theme})
