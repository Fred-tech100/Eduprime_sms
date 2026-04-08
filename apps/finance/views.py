"""EduPrime SMS - Finance Views | Developer: ElgonNova Tech Solutions"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count, Q
from apps.schools.views import school_required
from .models import FeeStructure, Payment, StudentFeeAssignment, FeeCategory, Invoice
from .forms import PaymentForm, FeeStructureForm, FeeCategoryForm
from apps.academics.models import Student
import json


@login_required
@school_required
def finance_dashboard(request):
    school = request.current_school
    total_collected = Payment.objects.filter(school=school, status='completed').aggregate(t=Sum('amount'))['t'] or 0
    total_expected = StudentFeeAssignment.objects.filter(student__school=school).aggregate(t=Sum('amount_due'))['t'] or 0
    total_outstanding = float(total_expected) - float(total_collected)
    collection_pct = round(float(total_collected)/float(total_expected)*100, 1) if total_expected else 0

    recent_payments = Payment.objects.filter(school=school).select_related(
        'student__user','received_by'
    ).order_by('-created_at')[:10]

    # Monthly collection data for chart
    from django.db.models.functions import TruncMonth
    monthly = Payment.objects.filter(school=school, status='completed').annotate(
        month=TruncMonth('payment_date')
    ).values('month').annotate(total=Sum('amount')).order_by('month')[:12]
    chart_labels = [str(m['month'].strftime('%b %Y')) if m['month'] else '' for m in monthly]
    chart_data = [float(m['total']) for m in monthly]

    # Outstanding by class
    from apps.academics.models import ClassLevel
    class_stats = []
    for cl in ClassLevel.objects.filter(school=school, is_active=True):
        exp = StudentFeeAssignment.objects.filter(student__school=school, student__stream__class_level=cl).aggregate(t=Sum('amount_due'))['t'] or 0
        coll = Payment.objects.filter(school=school, student__stream__class_level=cl, status='completed').aggregate(t=Sum('amount'))['t'] or 0
        class_stats.append({'name': cl.name, 'expected': float(exp), 'collected': float(coll), 'outstanding': float(exp)-float(coll)})

    context = {
        'page_title': 'Finance Management',
        'total_collected': total_collected,
        'total_expected': total_expected,
        'total_outstanding': total_outstanding,
        'collection_pct': collection_pct,
        'recent_payments': recent_payments,
        'chart_labels': json.dumps(chart_labels),
        'chart_data': json.dumps(chart_data),
        'class_stats': class_stats,
    }
    return render(request, 'finance/dashboard.html', context)


@login_required
@school_required
def record_payment(request):
    school = request.current_school
    form = PaymentForm(school, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        payment = form.save(commit=False)
        payment.school = school
        payment.received_by = request.user
        # Auto-generate receipt number
        last = Payment.objects.filter(school=school).count() + 1
        payment.receipt_number = f"RCP-{school.id:03d}-{last:06d}"
        payment.save()
        messages.success(request, f'Payment {payment.receipt_number} recorded. UGX {payment.amount:,.0f}')
        return redirect('finance:dashboard')
    students = Student.objects.filter(school=school, is_active=True).select_related('user','stream__class_level')
    return render(request, 'finance/record_payment.html', {
        'form': form, 'students': students, 'page_title': 'Record Payment'
    })


@login_required
@school_required
def payments_list(request):
    school = request.current_school
    payments = Payment.objects.filter(school=school).select_related('student__user','received_by').order_by('-payment_date')
    search = request.GET.get('q', '').strip()
    if search:
        payments = payments.filter(
            Q(student__user__first_name__icontains=search) |
            Q(student__user__last_name__icontains=search) |
            Q(receipt_number__icontains=search)
        )
    return render(request, 'finance/payments_list.html', {
        'payments': payments, 'search': search, 'page_title': 'Payment Records'
    })


@login_required
@school_required
def fee_structures(request):
    school = request.current_school
    structures = FeeStructure.objects.filter(school=school).select_related('class_level','fee_category','academic_year','term')
    form = FeeStructureForm(school, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        fs = form.save(commit=False)
        fs.school = school
        fs.save()
        messages.success(request, 'Fee structure saved!')
        return redirect('finance:fee_structures')
    return render(request, 'finance/fee_structures.html', {
        'structures': structures, 'form': form, 'page_title': 'Fee Structures'
    })


@login_required
@school_required
def student_account(request, student_id):
    school = request.current_school
    student = get_object_or_404(Student, pk=student_id, school=school)
    assignments = StudentFeeAssignment.objects.filter(student=student).select_related('fee_structure__fee_category')
    payments = Payment.objects.filter(student=student).order_by('-payment_date')
    total_due = sum(a.net_amount for a in assignments)
    total_paid = sum(float(p.amount) for p in payments.filter(status='completed'))
    return render(request, 'finance/student_account.html', {
        'student': student, 'assignments': assignments, 'payments': payments,
        'total_due': total_due, 'total_paid': total_paid, 'balance': total_due-total_paid,
        'page_title': f'{student.full_name} — Account',
    })
