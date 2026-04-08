"""
EduPrime SMS - SMS/Email Notification Utilities
Africa's Talking API integration for SMS
Developer: ElgonNova Tech Solutions
"""
import logging
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from .models import SMSNotification

logger = logging.getLogger(__name__)


def send_sms(school, phone_number: str, message: str, message_type: str = 'general',
             recipient_name: str = '') -> bool:
    """Send SMS via Africa's Talking API"""
    notification = SMSNotification.objects.create(
        school=school,
        recipient_phone=phone_number,
        recipient_name=recipient_name,
        message_type=message_type,
        message_body=message,
    )
    try:
        import africastalking
        africastalking.initialize(settings.AFRICASTALKING_USERNAME, settings.AFRICASTALKING_API_KEY)
        sms = africastalking.SMS
        response = sms.send(message, [phone_number])
        notification.status = 'sent'
        notification.api_response = str(response)
        if response.get('SMSMessageData', {}).get('Recipients'):
            cost = response['SMSMessageData']['Recipients'][0].get('cost', '')
            notification.cost = float(cost.replace('UGX ', '').strip()) if cost else None
        notification.save(update_fields=['status', 'api_response', 'cost'])
        logger.info(f"SMS sent to {phone_number}")
        return True
    except Exception as e:
        notification.status = 'failed'
        notification.api_response = str(e)
        notification.save(update_fields=['status', 'api_response'])
        logger.error(f"SMS to {phone_number} failed: {e}")
        return False


def send_fee_reminder(school, student):
    """Send fee reminder SMS to student's parent"""
    from apps.finance.models import StudentFeeAssignment
    assignments = StudentFeeAssignment.objects.filter(student=student)
    balance = sum(a.balance for a in assignments)
    if balance <= 0:
        return
    msg = (f"Dear {student.parent_name}, {student.full_name} has an "
           f"outstanding fee balance of UGX {balance:,.0f} at {school.name}. "
           f"Please clear promptly. Contact: {school.phone}")
    send_sms(school, student.parent_phone, msg, 'fee_reminder', student.parent_name)


def send_attendance_alert(school, student, date):
    """Alert parent when student is absent"""
    msg = (f"Dear {student.parent_name}, your child {student.full_name} "
           f"was ABSENT from {school.name} on {date.strftime('%d %B %Y')}. "
           f"Please contact the school: {school.phone}")
    send_sms(school, student.parent_phone, msg, 'attendance_alert', student.parent_name)


def send_results_notification(school, stream, term):
    """Notify parents that results are published"""
    from apps.academics.models import Student
    students = Student.objects.filter(stream=stream, is_active=True)
    msg = (f"Dear Parent, {term.name} results for {stream} are now available "
           f"at {school.name}. Contact school to collect report cards. "
           f"Tel: {school.phone}")
    for student in students:
        if student.parent_phone:
            send_sms(school, student.parent_phone, msg, 'result_release', student.parent_name)


def send_email_notification(subject: str, template: str, context: dict, recipients: list):
    """Generic email sender using Django templates"""
    try:
        html_body = render_to_string(f'emails/{template}.html', context)
        text_body = render_to_string(f'emails/{template}.txt', context)
        send_mail(subject, text_body, settings.DEFAULT_FROM_EMAIL, recipients, html_message=html_body)
        return True
    except Exception as e:
        logger.error(f"Email send failed: {e}")
        return False
