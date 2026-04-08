from django.contrib import admin
from .models import School, AcademicYear, Term, SchoolAnnouncement, SchoolEvent


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ['name', 'school_type', 'district', 'subscription_plan', 'is_active', 'created_at']
    list_filter = ['school_type', 'subscription_plan', 'is_active', 'region']
    search_fields = ['name', 'registration_number', 'district']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(AcademicYear)
class AcademicYearAdmin(admin.ModelAdmin):
    list_display = ['school', 'year', 'start_date', 'end_date', 'is_current']
    list_filter = ['school', 'is_current']


@admin.register(Term)
class TermAdmin(admin.ModelAdmin):
    list_display = ['academic_year', 'number', 'start_date', 'end_date', 'is_current']
    list_filter = ['number', 'is_current']


admin.site.register(SchoolAnnouncement)
admin.site.register(SchoolEvent)
