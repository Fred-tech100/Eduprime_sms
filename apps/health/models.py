"""
EduPrime SMS - Health Management Models
Developer: ElgonNova Tech Solutions
"""
from django.db import models


class HealthRecord(models.Model):
    student = models.OneToOneField('academics.Student', on_delete=models.CASCADE, related_name='health_record')
    blood_group = models.CharField(max_length=5, blank=True)
    height_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    weight_kg = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    allergies = models.TextField(blank=True)
    chronic_conditions = models.TextField(blank=True)
    disabilities = models.TextField(blank=True)
    vaccination_status = models.TextField(blank=True)
    medical_insurance = models.CharField(max_length=200, blank=True)
    doctor_name = models.CharField(max_length=200, blank=True)
    doctor_phone = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Health Record - {self.student}"


class SickBayLog(models.Model):
    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='sick_bay_logs')
    student = models.ForeignKey('academics.Student', on_delete=models.CASCADE, related_name='sick_bay_visits')
    visit_date = models.DateTimeField(auto_now_add=True)
    complaint = models.TextField()
    treatment = models.TextField(blank=True)
    medication_given = models.CharField(max_length=500, blank=True)
    temperature = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)
    outcome = models.CharField(
        max_length=30,
        choices=[('sent_home','Sent Home'),('treated','Treated & Returned'),('referred','Referred to Hospital'),('admitted','Admitted Sick Bay')],
        default='treated'
    )
    attended_by = models.CharField(max_length=200, blank=True)
    follow_up_required = models.BooleanField(default=False)
    parent_notified = models.BooleanField(default=False)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-visit_date']

    def __str__(self):
        return f"{self.student} - {self.visit_date.date()} - {self.complaint[:50]}"


class Vaccination(models.Model):
    student = models.ForeignKey('academics.Student', on_delete=models.CASCADE, related_name='vaccinations')
    vaccine_name = models.CharField(max_length=100)
    date_given = models.DateField()
    dose = models.CharField(max_length=20, blank=True)
    next_due_date = models.DateField(null=True, blank=True)
    administered_by = models.CharField(max_length=200, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student} - {self.vaccine_name} ({self.date_given})"
