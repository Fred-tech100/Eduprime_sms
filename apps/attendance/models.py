"""
EduPrime SMS - Attendance Models
Developer: ElgonNova Tech Solutions
"""
from django.db import models


class AttendanceRecord(models.Model):
    PRESENT = 'present'
    ABSENT = 'absent'
    LATE = 'late'
    EXCUSED = 'excused'
    STATUS_CHOICES = [(PRESENT,'Present'),(ABSENT,'Absent'),(LATE,'Late'),(EXCUSED,'Excused Absent')]

    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='attendance_records')
    student = models.ForeignKey('academics.Student', on_delete=models.CASCADE, related_name='attendance_records')
    stream = models.ForeignKey('academics.Stream', on_delete=models.CASCADE)
    date = models.DateField()
    period = models.IntegerField(null=True, blank=True)  # None = daily, 1-8 = period
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PRESENT)
    reason = models.CharField(max_length=200, blank=True)
    marked_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    marked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'date', 'period')
        ordering = ['-date', 'student__user__last_name']
        indexes = [
            models.Index(fields=['school', 'date']),
            models.Index(fields=['student', 'date']),
            models.Index(fields=['stream', 'date']),
        ]

    def __str__(self):
        return f"{self.student} - {self.date} - {self.status}"


class TeacherAttendance(models.Model):
    PRESENT = 'present'
    ABSENT = 'absent'
    LATE = 'late'
    LEAVE = 'on_leave'
    STATUS_CHOICES = [(PRESENT,'Present'),(ABSENT,'Absent'),(LATE,'Late'),(LEAVE,'On Leave')]

    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='teacher_attendance')
    teacher = models.ForeignKey('academics.Teacher', on_delete=models.CASCADE, related_name='attendance_records')
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PRESENT)
    reason = models.CharField(max_length=200, blank=True)
    marked_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    marked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('teacher', 'date')
        ordering = ['-date']

    def __str__(self):
        return f"{self.teacher} - {self.date} - {self.status}"


class AttendanceSummary(models.Model):
    """Pre-computed monthly summary for fast analytics queries"""
    school = models.ForeignKey('schools.School', on_delete=models.CASCADE)
    student = models.ForeignKey('academics.Student', on_delete=models.CASCADE, related_name='attendance_summaries')
    term = models.ForeignKey('schools.Term', on_delete=models.CASCADE)
    month = models.IntegerField()
    year = models.IntegerField()
    total_days = models.IntegerField(default=0)
    present_days = models.IntegerField(default=0)
    absent_days = models.IntegerField(default=0)
    late_days = models.IntegerField(default=0)
    excused_days = models.IntegerField(default=0)
    attendance_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    computed_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('student', 'term', 'month', 'year')

    def __str__(self):
        return f"{self.student} - {self.year}/{self.month} - {self.attendance_percentage}%"
