from django.contrib import admin
from .models import (ClassLevel, Stream, Subject, Teacher, Student,
                     Exam, ExamResult, GradingScale, GradingBand, ReportCard, Timetable)


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['admission_number', 'full_name', 'stream', 'gender', 'is_active']
    list_filter = ['school', 'stream__class_level', 'gender', 'is_active']
    search_fields = ['user__first_name', 'user__last_name', 'admission_number']
    raw_id_fields = ['user', 'stream', 'parent_user']


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'employee_id', 'school', 'is_headteacher', 'is_active']
    list_filter = ['school', 'is_active', 'is_headteacher']
    search_fields = ['user__first_name', 'user__last_name', 'employee_id']
    filter_horizontal = ['subjects', 'streams']


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ['name', 'exam_type', 'term', 'max_marks', 'is_published']
    list_filter = ['school', 'exam_type', 'is_published']


@admin.register(ExamResult)
class ExamResultAdmin(admin.ModelAdmin):
    list_display = ['student', 'exam', 'subject', 'marks', 'grade']
    list_filter = ['exam__school', 'subject', 'exam']
    search_fields = ['student__user__first_name', 'student__admission_number']


@admin.register(ReportCard)
class ReportCardAdmin(admin.ModelAdmin):
    list_display = ['report_id', 'student', 'term', 'division', 'position_in_class', 'is_published']
    list_filter = ['student__school', 'term', 'is_published']
    search_fields = ['report_id', 'student__user__first_name', 'student__admission_number']
    readonly_fields = ['report_id', 'generated_at']


admin.site.register(ClassLevel)
admin.site.register(Stream)
admin.site.register(Subject)
admin.site.register(GradingScale)
admin.site.register(GradingBand)
admin.site.register(Timetable)
