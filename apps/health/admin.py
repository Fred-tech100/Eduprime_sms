from django.contrib import admin
from .models import HealthRecord, SickBayLog, Vaccination


@admin.register(HealthRecord)
class HealthRecordAdmin(admin.ModelAdmin):
    list_display = ['student', 'blood_group', 'updated_at']
    search_fields = ['student__user__first_name', 'student__user__last_name', 'student__admission_number']
    raw_id_fields = ['student']


@admin.register(SickBayLog)
class SickBayLogAdmin(admin.ModelAdmin):
    list_display = ['student', 'visit_date', 'complaint', 'outcome', 'follow_up_required']
    list_filter = ['school', 'outcome', 'follow_up_required']
    date_hierarchy = 'visit_date'
    search_fields = ['student__user__first_name', 'student__user__last_name']


@admin.register(Vaccination)
class VaccinationAdmin(admin.ModelAdmin):
    list_display = ['student', 'vaccine_name', 'date_given', 'dose']
    list_filter = ['vaccine_name']
    search_fields = ['student__user__first_name', 'student__user__last_name']
