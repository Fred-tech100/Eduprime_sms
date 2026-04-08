"""
EduPrime SMS - Messaging Models (Internal + SMS/Email)
Developer: ElgonNova Tech Solutions
"""
from django.db import models


class Message(models.Model):
    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='sent_messages')
    recipients = models.ManyToManyField('accounts.User', related_name='received_messages', blank=True)
    subject = models.CharField(max_length=200)
    body = models.TextField()
    is_broadcast = models.BooleanField(default=False)
    broadcast_target = models.CharField(
        max_length=20,
        choices=[('all','All'),('teachers','Teachers'),('students','Students'),('parents','Parents'),('class','Class')],
        blank=True
    )
    broadcast_stream = models.ForeignKey('academics.Stream', on_delete=models.SET_NULL, null=True, blank=True)
    sent_at = models.DateTimeField(auto_now_add=True)
    is_draft = models.BooleanField(default=False)

    class Meta:
        ordering = ['-sent_at']

    def __str__(self):
        return f"[{self.sender}] {self.subject}"


class MessageRead(models.Model):
    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='read_receipts')
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    read_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('message', 'user')


class SMSNotification(models.Model):
    PENDING = 'pending'
    SENT = 'sent'
    FAILED = 'failed'
    STATUS_CHOICES = [(PENDING,'Pending'),(SENT,'Sent'),(FAILED,'Failed')]

    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='sms_notifications')
    recipient_phone = models.CharField(max_length=20)
    recipient_name = models.CharField(max_length=200, blank=True)
    message_type = models.CharField(
        max_length=30,
        choices=[('fee_reminder','Fee Reminder'),('attendance_alert','Attendance Alert'),('result_release','Results Released'),('general','General'),('emergency','Emergency')]
    )
    message_body = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PENDING)
    sent_at = models.DateTimeField(null=True, blank=True)
    api_response = models.TextField(blank=True)
    cost = models.DecimalField(max_digits=8, decimal_places=4, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"SMS to {self.recipient_phone} ({self.status})"
