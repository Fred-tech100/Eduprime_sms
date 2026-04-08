"""
EduPrime SMS - Academics Models
Ugandan curriculum: Primary (P1-P7), Secondary (S1-S6)
Developer: ElgonNova Tech Solutions
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class ClassLevel(models.Model):
    """P1-P7, S1-S6"""
    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='class_levels')
    name = models.CharField(max_length=20)          # e.g. "S4", "P6"
    level_number = models.IntegerField()            # 1-7 for primary, 1-6 for secondary
    level_type = models.CharField(max_length=20, choices=[('primary','Primary'),('secondary','Secondary')])
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('school', 'name')
        ordering = ['order', 'level_number']

    def __str__(self):
        return f"{self.school.short_name} - {self.name}"


class Stream(models.Model):
    """Class streams: S4 East, S4 West, S4 Sciences"""
    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='streams')
    class_level = models.ForeignKey(ClassLevel, on_delete=models.CASCADE, related_name='streams')
    name = models.CharField(max_length=50)          # e.g. "East", "West", "Sciences"
    display_name = models.CharField(max_length=100, blank=True)  # e.g. "S4 Sciences"
    capacity = models.IntegerField(default=45)
    class_teacher = models.ForeignKey('Teacher', on_delete=models.SET_NULL, null=True, blank=True, related_name='class_teacher_of')
    academic_year = models.ForeignKey('schools.AcademicYear', on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('class_level', 'name', 'academic_year')
        ordering = ['class_level__order', 'name']

    def __str__(self):
        return f"{self.class_level.name} {self.name}"

    @property
    def full_name(self):
        return f"{self.class_level.name} {self.name}"

    @property
    def student_count(self):
        return self.enrolled_students.filter(is_active=True).count()


class Subject(models.Model):
    """Subjects aligned to Ugandan NCDC curriculum"""
    CORE = 'core'
    ELECTIVE = 'elective'
    SUBSIDIARY = 'subsidiary'
    TYPE_CHOICES = [(CORE,'Core/Compulsory'), (ELECTIVE,'Elective'), (SUBSIDIARY,'Subsidiary')]

    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='subjects')
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, blank=True)
    subject_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default=CORE)
    class_levels = models.ManyToManyField(ClassLevel, related_name='subjects', blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('school', 'name')
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.school.short_name})"


class Teacher(models.Model):
    """Teacher profile with subject/class allocations"""
    user = models.OneToOneField('accounts.User', on_delete=models.CASCADE, related_name='teacher_profile')
    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='teachers')
    employee_id = models.CharField(max_length=20, unique=True)
    qualification = models.CharField(max_length=200, blank=True)
    specialization = models.CharField(max_length=200, blank=True)
    subjects = models.ManyToManyField(Subject, related_name='teachers', blank=True)
    streams = models.ManyToManyField(Stream, related_name='teachers', blank=True)
    date_joined = models.DateField()
    is_active = models.BooleanField(default=True)
    is_headteacher = models.BooleanField(default=False)
    is_deputy = models.BooleanField(default=False)
    salary_grade = models.CharField(max_length=20, blank=True)
    tsc_number = models.CharField(max_length=30, blank=True, verbose_name='TSC Number')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['user__last_name', 'user__first_name']

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.school.short_name}"

    @property
    def full_name(self):
        return self.user.get_full_name()


class Student(models.Model):
    """Student profile"""
    user = models.OneToOneField('accounts.User', on_delete=models.CASCADE, related_name='student_profile')
    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='students')
    admission_number = models.CharField(max_length=30, unique=True)
    stream = models.ForeignKey(Stream, on_delete=models.SET_NULL, null=True, related_name='enrolled_students')
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=[('M','Male'),('F','Female')])
    nationality = models.CharField(max_length=50, default='Ugandan')
    religion = models.CharField(max_length=50, blank=True)
    blood_group = models.CharField(max_length=5, blank=True)
    admission_date = models.DateField()
    is_active = models.BooleanField(default=True)
    is_boarder = models.BooleanField(default=False)

    # Parent/Guardian
    parent_name = models.CharField(max_length=200)
    parent_phone = models.CharField(max_length=20)
    parent_phone2 = models.CharField(max_length=20, blank=True)
    parent_email = models.EmailField(blank=True)
    parent_address = models.TextField(blank=True)
    parent_occupation = models.CharField(max_length=100, blank=True)
    guardian_name = models.CharField(max_length=200, blank=True)
    guardian_phone = models.CharField(max_length=20, blank=True)

    # Emergency
    emergency_contact = models.CharField(max_length=200, blank=True)
    emergency_phone = models.CharField(max_length=20, blank=True)

    # Previous school
    previous_school = models.CharField(max_length=200, blank=True)

    photo = models.ImageField(upload_to='student_photos/', null=True, blank=True)

    parent_user = models.ForeignKey(
        'accounts.User', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='children'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['stream__class_level__order', 'user__last_name']

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.admission_number})"

    @property
    def full_name(self):
        return self.user.get_full_name()

    @property
    def current_class(self):
        return str(self.stream) if self.stream else "Unassigned"


class TeacherSubjectAllocation(models.Model):
    """Assigns teachers to subjects in specific streams"""
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE, related_name='allocations')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    stream = models.ForeignKey(Stream, on_delete=models.CASCADE)
    academic_year = models.ForeignKey('schools.AcademicYear', on_delete=models.CASCADE)
    term = models.ForeignKey('schools.Term', on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        unique_together = ('teacher', 'subject', 'stream', 'academic_year')

    def __str__(self):
        return f"{self.teacher} → {self.subject} ({self.stream})"


class Exam(models.Model):
    """Exam definition"""
    CA = 'ca'
    MIDTERM = 'midterm'
    ENDTERM = 'endterm'
    MOCK = 'mock'
    EXAM_TYPE_CHOICES = [
        (CA, 'Continuous Assessment'), (MIDTERM, 'Mid-Term'),
        (ENDTERM, 'End of Term'), (MOCK, 'Mock/Pre-UNEB'),
    ]

    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='exams')
    name = models.CharField(max_length=100)
    exam_type = models.CharField(max_length=20, choices=EXAM_TYPE_CHOICES)
    term = models.ForeignKey('schools.Term', on_delete=models.CASCADE, related_name='exams')
    class_levels = models.ManyToManyField(ClassLevel, related_name='exams', blank=True)
    max_marks = models.IntegerField(default=100)
    weight_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=100)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    is_published = models.BooleanField(default=False)
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-term__academic_year__year', 'exam_type']

    def __str__(self):
        return f"{self.name} - {self.term}"


class ExamResult(models.Model):
    """Individual student exam result per subject"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='results')
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='results')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    marks = models.DecimalField(max_digits=6, decimal_places=2, validators=[MinValueValidator(0)])
    max_marks = models.DecimalField(max_digits=6, decimal_places=2, default=100)
    grade = models.CharField(max_length=5, blank=True)
    remarks = models.CharField(max_length=200, blank=True)
    is_absent = models.BooleanField(default=False)
    entered_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    entered_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('student', 'exam', 'subject')
        ordering = ['subject__name']

    def __str__(self):
        return f"{self.student} - {self.subject} ({self.exam}): {self.marks}"

    @property
    def percentage(self):
        if self.max_marks > 0:
            return (self.marks / self.max_marks) * 100
        return 0

    def compute_grade(self):
        """Compute grade based on school grading scale"""
        p = self.percentage
        grading = GradingScale.objects.filter(school=self.student.school).first()
        if not grading:
            # Default Uganda O-Level grading
            if p >= 80: return 'D1'
            elif p >= 70: return 'D2'
            elif p >= 60: return 'D3'
            elif p >= 55: return 'D4'
            elif p >= 50: return 'D5'
            elif p >= 45: return 'D6'
            elif p >= 40: return 'D7'
            elif p >= 35: return 'D8'
            else: return 'F9'
        return grading.get_grade(p)


class GradingScale(models.Model):
    """Custom grading scale per school"""
    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='grading_scales')
    level_type = models.CharField(max_length=20, choices=[('primary','Primary'),('secondary','Secondary')])
    name = models.CharField(max_length=50)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.school.short_name} - {self.name} ({self.level_type})"

    def get_grade(self, percentage):
        band = self.bands.filter(
            min_marks__lte=percentage, max_marks__gte=percentage
        ).first()
        return band.grade if band else 'N/A'


class GradingBand(models.Model):
    """Grade bands within a grading scale"""
    scale = models.ForeignKey(GradingScale, on_delete=models.CASCADE, related_name='bands')
    grade = models.CharField(max_length=5)     # D1, D2, A, B, C, ...
    label = models.CharField(max_length=50)    # Distinction, Credit, Pass
    min_marks = models.DecimalField(max_digits=5, decimal_places=2)
    max_marks = models.DecimalField(max_digits=5, decimal_places=2)
    points = models.IntegerField(default=0)    # For aggregate calculation
    remarks = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ['-min_marks']

    def __str__(self):
        return f"{self.grade} ({self.min_marks}-{self.max_marks}%)"


class ReportCard(models.Model):
    """Generated report card record"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='report_cards')
    term = models.ForeignKey('schools.Term', on_delete=models.CASCADE)
    exam = models.ForeignKey(Exam, on_delete=models.SET_NULL, null=True, blank=True)
    report_id = models.CharField(max_length=30, unique=True)  # e.g. RPT-2025-000821

    total_marks = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    average_marks = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    position_in_class = models.IntegerField(null=True, blank=True)
    total_students = models.IntegerField(null=True, blank=True)
    division = models.CharField(max_length=10, blank=True)    # Div I, Div II, ...
    aggregate = models.IntegerField(null=True, blank=True)    # For Primary

    class_teacher_remarks = models.TextField(blank=True)
    headteacher_remarks = models.TextField(blank=True)
    teacher_signature = models.ImageField(upload_to='signatures/', null=True, blank=True)
    headteacher_signature = models.ImageField(upload_to='signatures/', null=True, blank=True)

    pdf_file = models.FileField(upload_to='report_cards/', null=True, blank=True)
    qr_code = models.ImageField(upload_to='qr_codes/', null=True, blank=True)
    verification_url = models.URLField(blank=True)

    is_published = models.BooleanField(default=False)
    generated_at = models.DateTimeField(auto_now_add=True)
    generated_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)

    class Meta:
        unique_together = ('student', 'term')
        ordering = ['-generated_at']

    def __str__(self):
        return f"{self.report_id} - {self.student}"


class Timetable(models.Model):
    stream = models.ForeignKey(Stream, on_delete=models.CASCADE, related_name='timetable_entries')
    term = models.ForeignKey('schools.Term', on_delete=models.CASCADE)
    day = models.IntegerField(choices=[(0,'Monday'),(1,'Tuesday'),(2,'Wednesday'),(3,'Thursday'),(4,'Friday')])
    period_number = models.IntegerField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, null=True, blank=True)
    teacher = models.ForeignKey(Teacher, on_delete=models.SET_NULL, null=True, blank=True)
    room = models.CharField(max_length=50, blank=True)

    class Meta:
        ordering = ['day', 'period_number']

    def __str__(self):
        return f"{self.stream} - Day {self.day} Period {self.period_number}"
