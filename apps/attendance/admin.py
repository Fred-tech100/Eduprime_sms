from django.contrib import admin
from .models import AttendanceRecord, TeacherAttendance, AttendanceSummary


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ['student', 'date', 'status', 'marked_by']
    list_filter = ['school', 'status', 'date']
    date_hierarchy = 'date'


admin.site.register(TeacherAttendance)
admin.site.register(AttendanceSummary)
