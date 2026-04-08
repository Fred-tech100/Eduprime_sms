from django import forms
from .models import School, SchoolAnnouncement, SchoolEvent


class SchoolForm(forms.ModelForm):
    class Meta:
        model = School
        fields = ['name','short_name','school_type','registration_number','logo','motto',
                  'address','district','region','phone','email','website','po_box',
                  'primary_color','secondary_color','accent_color',
                  'current_academic_year','current_term','term_start_date','term_end_date',
                  'subscription_plan','max_students']
        widgets = {
            'name': forms.TextInput(attrs={'class':'form-control'}),
            'short_name': forms.TextInput(attrs={'class':'form-control'}),
            'school_type': forms.Select(attrs={'class':'form-select'}),
            'registration_number': forms.TextInput(attrs={'class':'form-control'}),
            'address': forms.Textarea(attrs={'class':'form-control','rows':2}),
            'district': forms.TextInput(attrs={'class':'form-control'}),
            'region': forms.TextInput(attrs={'class':'form-control'}),
            'phone': forms.TextInput(attrs={'class':'form-control'}),
            'email': forms.EmailInput(attrs={'class':'form-control'}),
            'website': forms.URLInput(attrs={'class':'form-control'}),
            'primary_color': forms.TextInput(attrs={'class':'form-control','type':'color'}),
            'secondary_color': forms.TextInput(attrs={'class':'form-control','type':'color'}),
            'accent_color': forms.TextInput(attrs={'class':'form-control','type':'color'}),
            'term_start_date': forms.DateInput(attrs={'class':'form-control','type':'date'}),
            'term_end_date': forms.DateInput(attrs={'class':'form-control','type':'date'}),
            'subscription_plan': forms.Select(attrs={'class':'form-select'}),
            'current_term': forms.Select(attrs={'class':'form-select'}),
            'max_students': forms.NumberInput(attrs={'class':'form-control'}),
        }


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = SchoolAnnouncement
        fields = ['title','content','target_audience','is_pinned','expires_at']
        widgets = {
            'title': forms.TextInput(attrs={'class':'form-control'}),
            'content': forms.Textarea(attrs={'class':'form-control','rows':4}),
            'target_audience': forms.Select(attrs={'class':'form-select'}),
            'is_pinned': forms.CheckboxInput(attrs={'class':'form-check-input'}),
            'expires_at': forms.DateTimeInput(attrs={'class':'form-control','type':'datetime-local'}),
        }


class EventForm(forms.ModelForm):
    class Meta:
        model = SchoolEvent
        fields = ['title','description','event_type','start_datetime','end_datetime','venue']
        widgets = {
            'title': forms.TextInput(attrs={'class':'form-control'}),
            'description': forms.Textarea(attrs={'class':'form-control','rows':3}),
            'event_type': forms.Select(attrs={'class':'form-select'}),
            'start_datetime': forms.DateTimeInput(attrs={'class':'form-control','type':'datetime-local'}),
            'end_datetime': forms.DateTimeInput(attrs={'class':'form-control','type':'datetime-local'}),
            'venue': forms.TextInput(attrs={'class':'form-control'}),
        }
