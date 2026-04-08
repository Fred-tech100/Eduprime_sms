from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from apps.schools.views import school_required
from .models import Message


@login_required
@school_required
def inbox(request):
    school = request.current_school
    messages_qs = Message.objects.filter(school=school, recipients=request.user).select_related('sender').order_by('-sent_at')
    return render(request, 'messaging/inbox.html', {'messages': messages_qs, 'page_title': 'Inbox'})


@login_required
@school_required
def compose(request):
    from apps.accounts.models import User
    school = request.current_school
    if request.method == 'POST':
        subject = request.POST.get('subject')
        body = request.POST.get('body')
        recipient_ids = request.POST.getlist('recipients')
        msg = Message.objects.create(school=school, sender=request.user, subject=subject, body=body)
        recipients = User.objects.filter(pk__in=recipient_ids, school=school)
        msg.recipients.set(recipients)
        from django.contrib import messages as dj_messages
        dj_messages.success(request, 'Message sent.')
        return redirect('messaging:inbox')
    from django.shortcuts import redirect
    users = User.objects.filter(school=school, is_active=True).exclude(pk=request.user.pk)
    return render(request, 'messaging/compose.html', {'users': users, 'page_title': 'Compose Message'})
