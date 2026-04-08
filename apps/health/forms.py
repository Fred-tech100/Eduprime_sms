"""EduPrime SMS - Health Management Forms | ElgonNova Tech Solutions"""
from django import forms
from .models import HealthRecord, SickBayLog, Vaccination


class HealthRecordForm(forms.ModelForm):
    class Meta:
        model = HealthRecord
        fields = ['blood_group','height_cm','weight_kg','allergies','chronic_conditions',
                  'disabilities','vaccination_status','medical_insurance','doctor_name','doctor_phone']
        widgets = {
            'blood_group': forms.TextInput(attrs={'class':'form-control','placeholder':'e.g. O+'}),
            'height_cm': forms.NumberInput(attrs={'class':'form-control','placeholder':'e.g. 165.0','step':'0.1'}),
            'weight_kg': forms.NumberInput(attrs={'class':'form-control','placeholder':'e.g. 55.0','step':'0.1'}),
            'allergies': forms.Textarea(attrs={'class':'form-control','rows':2,'placeholder':'List any known allergies...'}),
            'chronic_conditions': forms.Textarea(attrs={'class':'form-control','rows':2,'placeholder':'e.g. Asthma, Diabetes...'}),
            'disabilities': forms.Textarea(attrs={'class':'form-control','rows':2,'placeholder':'Any physical or learning disabilities...'}),
            'vaccination_status': forms.Textarea(attrs={'class':'form-control','rows':2,'placeholder':'e.g. COVID-19 vaccinated, Hepatitis B...'}),
            'medical_insurance': forms.TextInput(attrs={'class':'form-control','placeholder':'e.g. AAR Health Services'}),
            'doctor_name': forms.TextInput(attrs={'class':'form-control','placeholder':'Family doctor name'}),
            'doctor_phone': forms.TextInput(attrs={'class':'form-control','placeholder':'+256 700 000000'}),
        }


class SickBayLogForm(forms.ModelForm):
    class Meta:
        model = SickBayLog
        fields = ['student','complaint','treatment','medication_given','temperature','outcome',
                  'attended_by','follow_up_required','parent_notified','notes']
        widgets = {
            'student': forms.Select(attrs={'class':'form-select select2'}),
            'complaint': forms.Textarea(attrs={'class':'form-control','rows':3,'placeholder':'Describe the complaint or symptoms...'}),
            'treatment': forms.Textarea(attrs={'class':'form-control','rows':2,'placeholder':'Treatment administered...'}),
            'medication_given': forms.TextInput(attrs={'class':'form-control','placeholder':'e.g. Paracetamol 500mg x2'}),
            'temperature': forms.NumberInput(attrs={'class':'form-control','placeholder':'e.g. 37.5','step':'0.1'}),
            'outcome': forms.Select(attrs={'class':'form-select'}),
            'attended_by': forms.TextInput(attrs={'class':'form-control','placeholder':'Name of nurse or person who attended'}),
            'notes': forms.Textarea(attrs={'class':'form-control','rows':2,'placeholder':'Additional notes...'}),
        }

    def __init__(self, school, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from apps.academics.models import Student
        self.fields['student'].queryset = Student.objects.filter(school=school, is_active=True).select_related('user')
        self.fields['student'].label_from_instance = lambda s: f"{s.full_name} ({s.admission_number}) — {s.current_class}"


class VaccinationForm(forms.ModelForm):
    class Meta:
        model = Vaccination
        fields = ['vaccine_name','date_given','dose','next_due_date','administered_by','notes']
        widgets = {
            'vaccine_name': forms.TextInput(attrs={'class':'form-control','placeholder':'e.g. Hepatitis B'}),
            'date_given': forms.DateInput(attrs={'class':'form-control','type':'date'}),
            'dose': forms.TextInput(attrs={'class':'form-control','placeholder':'e.g. Dose 1 of 3'}),
            'next_due_date': forms.DateInput(attrs={'class':'form-control','type':'date'}),
            'administered_by': forms.TextInput(attrs={'class':'form-control','placeholder':'Health worker name'}),
            'notes': forms.Textarea(attrs={'class':'form-control','rows':2}),
        }