"""
EduPrime SMS - Reports Models
Developer: ElgonNova Tech Solutions
"""
from django.db import models
from django.conf import settings
from django.utils import timezone


class ReportTemplate(models.Model):
    """Predefined report templates"""
    REPORT_TYPES = [
        ('academic', 'Academic Report'),
        ('attendance', 'Attendance Report'),
        ('financial', 'Financial Report'),
        ('student', 'Student Profile'),
        ('teacher', 'Teacher Report'),
        ('class', 'Class Report'),
        ('school', 'School Performance'),
        ('custom', 'Custom Report'),
    ]
    
    name = models.CharField(max_length=100)
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES)
    description = models.TextField(blank=True)
    template_content = models.TextField()  # HTML/JSON template
    fields_available = models.JSONField(default=list)  # Available fields to include
    default_fields = models.JSONField(default=list)  # Default fields to include
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['report_type', 'name']
    
    def __str__(self):
        return f"{self.get_report_type_display()} - {self.name}"


class GeneratedReport(models.Model):
    """Store generated reports history"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('generating', 'Generating'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    FORMAT_CHOICES = [
        ('pdf', 'PDF'),
        ('excel', 'Excel'),
        ('csv', 'CSV'),
        ('html', 'HTML'),
    ]
    
    report_template = models.ForeignKey(ReportTemplate, on_delete=models.SET_NULL, null=True)
    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='generated_reports')
    title = models.CharField(max_length=200)
    report_type = models.CharField(max_length=20)
    parameters = models.JSONField(default=dict)  # Report parameters (date range, class, etc.)
    format = models.CharField(max_length=10, choices=FORMAT_CHOICES, default='pdf')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    file = models.FileField(upload_to='reports/%Y/%m/', null=True, blank=True)
    file_size = models.IntegerField(default=0)  # Size in bytes
    download_count = models.IntegerField(default=0)
    error_message = models.TextField(blank=True)
    generated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='generated_reports')
    generated_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)  # Auto-delete after period
    
    class Meta:
        ordering = ['-generated_at']
    
    def __str__(self):
        return f"{self.title} - {self.generated_at.strftime('%Y-%m-%d %H:%M')}"
    
    @property
    def is_expired(self):
        if self.expires_at:
            return timezone.now() > self.expires_at
        return False


class ScheduledReport(models.Model):
    """Schedule recurring reports"""
    FREQUENCY_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('termly', 'Termly'),
        ('annually', 'Annually'),
    ]
    
    report_template = models.ForeignKey(ReportTemplate, on_delete=models.CASCADE)
    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='scheduled_reports')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES)
    parameters = models.JSONField(default=dict)  # Default parameters for scheduled run
    format = models.CharField(max_length=10, choices=GeneratedReport.FORMAT_CHOICES, default='pdf')
    recipients = models.JSONField(default=list)  # List of email addresses
    is_active = models.BooleanField(default=True)
    last_run = models.DateTimeField(null=True, blank=True)
    next_run = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['next_run']
    
    def __str__(self):
        return f"{self.name} ({self.get_frequency_display()})"


class ReportExport(models.Model):
    """Track report exports for audit"""
    report = models.ForeignKey(GeneratedReport, on_delete=models.CASCADE, related_name='exports')
    exported_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    exported_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    export_format = models.CharField(max_length=10)
    is_success = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-exported_at']
    
    def __str__(self):
        return f"{self.report.title} - {self.exported_by} - {self.exported_at}"


class ReportAnalytics(models.Model):
    """Track report usage analytics"""
    report_template = models.ForeignKey(ReportTemplate, on_delete=models.CASCADE, related_name='analytics')
    school = models.ForeignKey('schools.School', on_delete=models.CASCADE)
    generated_count = models.IntegerField(default=0)
    downloaded_count = models.IntegerField(default=0)
    average_generation_time = models.FloatField(default=0.0)  # in seconds
    last_generated = models.DateTimeField(null=True, blank=True)
    date = models.DateField(auto_now_add=True)
    
    class Meta:
        unique_together = ('report_template', 'school', 'date')
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.report_template.name} - {self.date}"