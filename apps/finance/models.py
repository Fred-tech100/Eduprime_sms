"""
EduPrime SMS - Finance Models (UGX Currency)
Developer: ElgonNova Tech Solutions
"""
from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class FeeCategory(models.Model):
    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='fee_categories')
    name = models.CharField(max_length=100)   # Tuition, Boarding, Uniform, etc.
    description = models.TextField(blank=True)
    is_mandatory = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('school', 'name')
        verbose_name_plural = 'Fee Categories'

    def __str__(self):
        return f"{self.name} ({self.school.short_name})"


class FeeStructure(models.Model):
    """Fee amounts per class level per term"""
    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='fee_structures')
    academic_year = models.ForeignKey('schools.AcademicYear', on_delete=models.CASCADE)
    term = models.ForeignKey('schools.Term', on_delete=models.CASCADE, null=True, blank=True)
    class_level = models.ForeignKey('academics.ClassLevel', on_delete=models.CASCADE)
    fee_category = models.ForeignKey(FeeCategory, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal('0'))])
    currency = models.CharField(max_length=5, default='UGX')
    due_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('school', 'academic_year', 'term', 'class_level', 'fee_category')

    def __str__(self):
        return f"{self.class_level} - {self.fee_category}: UGX {self.amount:,.0f}"


class StudentFeeAssignment(models.Model):
    """Individual fee assignment to student"""
    student = models.ForeignKey('academics.Student', on_delete=models.CASCADE, related_name='fee_assignments')
    fee_structure = models.ForeignKey(FeeStructure, on_delete=models.CASCADE)
    amount_due = models.DecimalField(max_digits=12, decimal_places=2)
    discount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount_reason = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'fee_structure')

    @property
    def net_amount(self):
        return self.amount_due - self.discount

    @property
    def amount_paid(self):
        return sum(p.amount for p in self.payments.filter(status='completed'))

    @property
    def balance(self):
        return self.net_amount - self.amount_paid

    @property
    def is_fully_paid(self):
        return self.balance <= 0

    def __str__(self):
        return f"{self.student} - UGX {self.net_amount:,.0f}"


class Payment(models.Model):
    COMPLETED = 'completed'
    PENDING = 'pending'
    CANCELLED = 'cancelled'
    REFUNDED = 'refunded'
    STATUS_CHOICES = [(COMPLETED,'Completed'),(PENDING,'Pending'),(CANCELLED,'Cancelled'),(REFUNDED,'Refunded')]

    CASH = 'cash'
    MOBILE_MONEY = 'mobile_money'
    BANK_TRANSFER = 'bank_transfer'
    CHEQUE = 'cheque'
    METHOD_CHOICES = [(CASH,'Cash'),(MOBILE_MONEY,'Mobile Money'),(BANK_TRANSFER,'Bank Transfer'),(CHEQUE,'Cheque')]

    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='payments')
    student = models.ForeignKey('academics.Student', on_delete=models.CASCADE, related_name='payments')
    fee_assignment = models.ForeignKey(StudentFeeAssignment, on_delete=models.CASCADE, related_name='payments', null=True, blank=True)
    receipt_number = models.CharField(max_length=30, unique=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    currency = models.CharField(max_length=5, default='UGX')
    payment_method = models.CharField(max_length=20, choices=METHOD_CHOICES, default=CASH)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=PENDING)
    payment_date = models.DateField()
    reference_number = models.CharField(max_length=100, blank=True)  # Bank ref, MM transaction
    notes = models.TextField(blank=True)
    received_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, related_name='payments_received')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-payment_date', '-created_at']

    def __str__(self):
        return f"{self.receipt_number} - {self.student} - UGX {self.amount:,.0f}"


class Invoice(models.Model):
    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='invoices')
    student = models.ForeignKey('academics.Student', on_delete=models.CASCADE, related_name='invoices')
    invoice_number = models.CharField(max_length=30, unique=True)
    term = models.ForeignKey('schools.Term', on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    due_date = models.DateField()
    is_sent = models.BooleanField(default=False)
    sent_at = models.DateTimeField(null=True, blank=True)
    pdf_file = models.FileField(upload_to='invoices/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def balance(self):
        return self.total_amount - self.amount_paid

    @property
    def is_overdue(self):
        from django.utils import timezone
        return self.balance > 0 and self.due_date < timezone.now().date()

    def __str__(self):
        return f"{self.invoice_number} - {self.student}"


class Expense(models.Model):
    """School operational expenses"""
    school = models.ForeignKey('schools.School', on_delete=models.CASCADE, related_name='expenses')
    category = models.CharField(max_length=100)
    description = models.TextField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    expense_date = models.DateField()
    approved_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, related_name='approved_expenses')
    receipt_image = models.ImageField(upload_to='expense_receipts/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-expense_date']

    def __str__(self):
        return f"{self.category} - UGX {self.amount:,.0f} ({self.expense_date})"
