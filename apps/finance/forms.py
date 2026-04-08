from django import forms
from .models import Payment, FeeStructure, FeeCategory
from apps.academics.models import Student, ClassLevel
from apps.schools.models import AcademicYear, Term


class PaymentForm(forms.ModelForm):
    def __init__(self, school, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['student'].queryset = Student.objects.filter(school=school, is_active=True).select_related('user')
        self.fields['student'].label_from_instance = lambda s: f"{s.full_name} ({s.admission_number})"

    class Meta:
        model = Payment
        fields = ['student','amount','payment_method','payment_date','reference_number','notes']
        widgets = {
            'student': forms.Select(attrs={'class':'form-select select2'}),
            'amount': forms.NumberInput(attrs={'class':'form-control','placeholder':'0'}),
            'payment_method': forms.Select(attrs={'class':'form-select'}),
            'payment_date': forms.DateInput(attrs={'class':'form-control','type':'date'}),
            'reference_number': forms.TextInput(attrs={'class':'form-control','placeholder':'Mobile Money / Bank ref'}),
            'notes': forms.Textarea(attrs={'class':'form-control','rows':2}),
        }


class FeeStructureForm(forms.ModelForm):
    def __init__(self, school, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['class_level'].queryset = ClassLevel.objects.filter(school=school)
        self.fields['academic_year'].queryset = AcademicYear.objects.filter(school=school)
        self.fields['term'].queryset = Term.objects.filter(academic_year__school=school)
        self.fields['fee_category'].queryset = FeeCategory.objects.filter(school=school)

    class Meta:
        model = FeeStructure
        fields = ['class_level','fee_category','academic_year','term','amount','due_date']
        widgets = {
            'class_level': forms.Select(attrs={'class':'form-select'}),
            'fee_category': forms.Select(attrs={'class':'form-select'}),
            'academic_year': forms.Select(attrs={'class':'form-select'}),
            'term': forms.Select(attrs={'class':'form-select'}),
            'amount': forms.NumberInput(attrs={'class':'form-control'}),
            'due_date': forms.DateInput(attrs={'class':'form-control','type':'date'}),
        }


class FeeCategoryForm(forms.ModelForm):
    class Meta:
        model = FeeCategory
        fields = ['name','description','is_mandatory']
        widgets = {
            'name': forms.TextInput(attrs={'class':'form-control'}),
            'description': forms.Textarea(attrs={'class':'form-control','rows':2}),
        }
