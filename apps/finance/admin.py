from django.contrib import admin
from .models import FeeCategory, FeeStructure, Payment, StudentFeeAssignment, Invoice, Expense


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['receipt_number', 'student', 'amount', 'payment_method', 'status', 'payment_date']
    list_filter = ['school', 'status', 'payment_method']
    search_fields = ['receipt_number', 'student__user__first_name', 'student__admission_number']


admin.site.register(FeeCategory)
admin.site.register(FeeStructure)
admin.site.register(StudentFeeAssignment)
admin.site.register(Invoice)
admin.site.register(Expense)
