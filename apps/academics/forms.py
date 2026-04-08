"""EduPrime SMS - Academics Forms"""
from django import forms
from .models import Student, Teacher, Stream, Subject, Exam, ExamResult, ClassLevel


class StudentForm(forms.ModelForm):
    first_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class':'form-control'}))
    last_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class':'form-control'}))
    email = forms.EmailField(required=False, widget=forms.EmailInput(attrs={'class':'form-control'}))

    def __init__(self, school, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['stream'].queryset = Stream.objects.filter(school=school, is_active=True)

    class Meta:
        model = Student
        fields = ['admission_number','stream','date_of_birth','gender','religion',
                  'blood_group','admission_date','is_boarder',
                  'parent_name','parent_phone','parent_phone2','parent_email',
                  'parent_address','emergency_contact','emergency_phone','photo']
        widgets = {
            'admission_number': forms.TextInput(attrs={'class':'form-control'}),
            'stream': forms.Select(attrs={'class':'form-select'}),
            'date_of_birth': forms.DateInput(attrs={'class':'form-control','type':'date'}),
            'gender': forms.Select(attrs={'class':'form-select'}),
            'religion': forms.TextInput(attrs={'class':'form-control'}),
            'blood_group': forms.TextInput(attrs={'class':'form-control'}),
            'admission_date': forms.DateInput(attrs={'class':'form-control','type':'date'}),
            'parent_name': forms.TextInput(attrs={'class':'form-control'}),
            'parent_phone': forms.TextInput(attrs={'class':'form-control'}),
            'parent_phone2': forms.TextInput(attrs={'class':'form-control'}),
            'parent_email': forms.EmailInput(attrs={'class':'form-control'}),
            'parent_address': forms.Textarea(attrs={'class':'form-control','rows':2}),
            'emergency_contact': forms.TextInput(attrs={'class':'form-control'}),
            'emergency_phone': forms.TextInput(attrs={'class':'form-control'}),
        }


class TeacherForm(forms.ModelForm):
    first_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class':'form-control'}))
    last_name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class':'form-control'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class':'form-control'}))
    phone = forms.CharField(max_length=20, required=False, widget=forms.TextInput(attrs={'class':'form-control'}))

    def __init__(self, school, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['subjects'].queryset = Subject.objects.filter(school=school)

    class Meta:
        model = Teacher
        fields = ['employee_id','qualification','specialization','subjects','date_joined','tsc_number','is_headteacher','is_deputy']
        widgets = {
            'employee_id': forms.TextInput(attrs={'class':'form-control'}),
            'qualification': forms.TextInput(attrs={'class':'form-control'}),
            'specialization': forms.TextInput(attrs={'class':'form-control'}),
            'subjects': forms.SelectMultiple(attrs={'class':'form-select'}),
            'date_joined': forms.DateInput(attrs={'class':'form-control','type':'date'}),
            'tsc_number': forms.TextInput(attrs={'class':'form-control'}),
        }


class SubjectForm(forms.ModelForm):
    def __init__(self, school, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['class_levels'].queryset = ClassLevel.objects.filter(school=school)

    class Meta:
        model = Subject
        fields = ['name','code','subject_type','class_levels','description']
        widgets = {
            'name': forms.TextInput(attrs={'class':'form-control'}),
            'code': forms.TextInput(attrs={'class':'form-control'}),
            'subject_type': forms.Select(attrs={'class':'form-select'}),
            'class_levels': forms.SelectMultiple(attrs={'class':'form-select'}),
            'description': forms.Textarea(attrs={'class':'form-control','rows':2}),
        }


class ExamForm(forms.ModelForm):
    def __init__(self, school, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from apps.schools.models import Term
        self.fields['term'].queryset = Term.objects.filter(academic_year__school=school)
        self.fields['class_levels'].queryset = ClassLevel.objects.filter(school=school)

    class Meta:
        model = Exam
        fields = ['name','exam_type','term','class_levels','max_marks','weight_percentage','start_date','end_date']
        widgets = {
            'name': forms.TextInput(attrs={'class':'form-control'}),
            'exam_type': forms.Select(attrs={'class':'form-select'}),
            'term': forms.Select(attrs={'class':'form-select'}),
            'class_levels': forms.SelectMultiple(attrs={'class':'form-select'}),
            'max_marks': forms.NumberInput(attrs={'class':'form-control'}),
            'weight_percentage': forms.NumberInput(attrs={'class':'form-control'}),
            'start_date': forms.DateInput(attrs={'class':'form-control','type':'date'}),
            'end_date': forms.DateInput(attrs={'class':'form-control','type':'date'}),
        }


class ExamResultForm(forms.ModelForm):
    class Meta:
        model = ExamResult
        fields = ['marks','remarks','is_absent']
        widgets = {
            'marks': forms.NumberInput(attrs={'class':'form-control','step':'0.5'}),
            'remarks': forms.TextInput(attrs={'class':'form-control'}),
        }


class StreamForm(forms.ModelForm):
    def __init__(self, school, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['class_level'].queryset = ClassLevel.objects.filter(school=school)

    class Meta:
        model = Stream
        fields = ['class_level','name','capacity']
        widgets = {
            'class_level': forms.Select(attrs={'class':'form-select'}),
            'name': forms.TextInput(attrs={'class':'form-control'}),
            'capacity': forms.NumberInput(attrs={'class':'form-control'}),
        }


class BulkResultUploadForm(forms.Form):
    exam = forms.ModelChoiceField(queryset=Exam.objects.none(), widget=forms.Select(attrs={'class':'form-select'}))
    excel_file = forms.FileField(widget=forms.FileInput(attrs={'class':'form-control','accept':'.xlsx,.xls,.csv'}))

    def __init__(self, school, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['exam'].queryset = Exam.objects.filter(school=school)
