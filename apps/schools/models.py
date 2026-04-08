"""
EduPrime SMS - Schools Models (Multi-Tenant Core)
Developer: ElgonNova Tech Solutions
"""
from django.db import models
from django.utils import timezone


class School(models.Model):
    PRIMARY = 'primary'
    SECONDARY = 'secondary'
    BOTH = 'both'
    TYPE_CHOICES = [(PRIMARY, 'Primary School'), (SECONDARY, 'Secondary School'), (BOTH, 'Combined (P+S)')]

    name = models.CharField(max_length=200)
    short_name = models.CharField(max_length=20, blank=True)
    school_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default=SECONDARY)
    registration_number = models.CharField(max_length=50, unique=True)
    logo = models.ImageField(upload_to='school_logos/', null=True, blank=True)
    motto = models.CharField(max_length=200, blank=True)

    # Contact
    address = models.TextField()
    district = models.CharField(max_length=100)
    region = models.CharField(max_length=100, default='Central')
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    po_box = models.CharField(max_length=50, blank=True)

    # Theme customization
    primary_color = models.CharField(max_length=7, default='#1E3A8A')
    secondary_color = models.CharField(max_length=7, default='#F59E0B')
    accent_color = models.CharField(max_length=7, default='#16A34A')

    # Academic config
    current_academic_year = models.CharField(max_length=20, default='2024/2025')
    current_term = models.IntegerField(choices=[(1,'Term 1'),(2,'Term 2'),(3,'Term 3')], default=1)
    term_start_date = models.DateField(null=True, blank=True)
    term_end_date = models.DateField(null=True, blank=True)

    # SaaS
    is_active = models.BooleanField(default=True)
    subscription_plan = models.CharField(
        max_length=20,
        choices=[('free','Free'),('basic','Basic'),('premium','Premium'),('enterprise','Enterprise')],
        default='basic'
    )
    subscription_expiry = models.DateField(null=True, blank=True)
    max_students = models.IntegerField(default=500)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'School'
        verbose_name_plural = 'Schools'
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def is_primary(self):
        return self.school_type in [self.PRIMARY, self.BOTH]

    @property
    def is_secondary(self):
        return self.school_type in [self.SECONDARY, self.BOTH]


class AcademicYear(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='academic_years')
    year = models.CharField(max_length=20)  # e.g. "2024/2025"
    start_date = models.DateField()
    end_date = models.DateField()
    is_current = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('school', 'year')
        ordering = ['-year']

    def __str__(self):
        return f"{self.school.short_name or self.school.name} - {self.year}"


class Term(models.Model):
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name='terms')
    number = models.IntegerField(choices=[(1,'Term 1'),(2,'Term 2'),(3,'Term 3')])
    name = models.CharField(max_length=50)
    start_date = models.DateField()
    end_date = models.DateField()
    is_current = models.BooleanField(default=False)

    class Meta:
        unique_together = ('academic_year', 'number')
        ordering = ['number']

    def __str__(self):
        return f"{self.academic_year} - Term {self.number}"


class SchoolAnnouncement(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='announcements')
    title = models.CharField(max_length=200)
    content = models.TextField()
    target_audience = models.CharField(
        max_length=20,
        choices=[('all','Everyone'),('teachers','Teachers'),('students','Students'),('parents','Parents')],
        default='all'
    )
    is_pinned = models.BooleanField(default=False)
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-is_pinned', '-created_at']

    def __str__(self):
        return self.title


class SchoolEvent(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='events')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    event_type = models.CharField(
        max_length=30,
        choices=[('academic','Academic'),('sports','Sports'),('cultural','Cultural'),('holiday','Holiday'),('meeting','Meeting'),('other','Other')],
        default='other'
    )
    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField(null=True, blank=True)
    venue = models.CharField(max_length=200, blank=True)
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['start_datetime']

    def __str__(self):
        return f"{self.title} - {self.start_datetime.date()}"
