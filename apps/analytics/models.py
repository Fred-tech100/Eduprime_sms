"""
EduPrime SMS - Analytics Models (Pre-computed for fast dashboards)
Developer: ElgonNova Tech Solutions
"""
from django.db import models


class AcademicSnapshot(models.Model):
    """Pre-computed academic performance snapshot per term/stream"""
    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='academic_snapshots')
    stream = models.ForeignKey('academics.Stream', on_delete=models.CASCADE, null=True, blank=True)
    term = models.ForeignKey('schools.Term', on_delete=models.CASCADE)
    exam = models.ForeignKey('academics.Exam', on_delete=models.CASCADE, null=True, blank=True)
    subject = models.ForeignKey('academics.Subject', on_delete=models.CASCADE, null=True, blank=True)

    total_students = models.IntegerField(default=0)
    students_sat = models.IntegerField(default=0)
    average_marks = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    highest_marks = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    lowest_marks = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    pass_count = models.IntegerField(default=0)
    fail_count = models.IntegerField(default=0)
    div1_count = models.IntegerField(default=0)
    div2_count = models.IntegerField(default=0)
    div3_count = models.IntegerField(default=0)
    div4_count = models.IntegerField(default=0)

    computed_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [models.Index(fields=['school', 'term'])]

    def __str__(self):
        return f"Snapshot: {self.school} - {self.term}"

    @property
    def pass_rate(self):
        if self.students_sat > 0:
            return round((self.pass_count / self.students_sat) * 100, 1)
        return 0


class FinanceSnapshot(models.Model):
    """Pre-computed finance snapshot per term"""
    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='finance_snapshots')
    term = models.ForeignKey('schools.Term', on_delete=models.CASCADE)
    class_level = models.ForeignKey('academics.ClassLevel', on_delete=models.CASCADE, null=True, blank=True)

    total_expected = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    total_collected = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    total_outstanding = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    fully_paid_students = models.IntegerField(default=0)
    partial_paid_students = models.IntegerField(default=0)
    unpaid_students = models.IntegerField(default=0)
    collection_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    computed_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('school', 'term', 'class_level')

    def __str__(self):
        return f"Finance Snapshot: {self.school} - {self.term}"


class AttendanceSnapshot(models.Model):
    """Pre-computed attendance stats per week"""
    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='attendance_snapshots')
    stream = models.ForeignKey('academics.Stream', on_delete=models.CASCADE, null=True, blank=True)
    week_start = models.DateField()
    week_end = models.DateField()

    total_expected = models.IntegerField(default=0)
    total_present = models.IntegerField(default=0)
    total_absent = models.IntegerField(default=0)
    total_late = models.IntegerField(default=0)
    attendance_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    computed_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [models.Index(fields=['school', 'week_start'])]

    def __str__(self):
        return f"Attendance Snapshot: {self.school} - w/c {self.week_start}"
