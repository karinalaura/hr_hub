from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.forms import TextInput, Select, NumberInput, EmailInput, Textarea, PasswordInput
from .models import Ticket, TicketUpdate, Employee, Division, StationUnit, TicketStatus

class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=TextInput(attrs={'class': 'form-control', 'autocomplete': 'username'})
    )
    password = forms.CharField(
        widget=PasswordInput(attrs={'class': 'form-control', 'autocomplete': 'current-password'})
    )

class TicketUpdateForm(forms.ModelForm):
    status = forms.ModelChoiceField(queryset=TicketStatus.objects.all(), required=False, empty_label='(No change)', widget=Select(attrs={'class': 'form-control'}))

    class Meta:
        model = TicketUpdate

        fields = [
            'action',
            'note',
        ]

        widgets = {
            'action': Select(attrs={'class': 'form-control'}),
            'note': Textarea(attrs={'rows': 4, 'class': 'form-control'})
        }

class TicketCreateForm(forms.ModelForm):

    class Meta:
        model = Ticket

        fields = [
            "category",
            "subject",
            "description",
            "assigned_to",
        ]

        widgets = {
            "category": Select(attrs={"class": "form-control"}),
            "subject": TextInput(attrs={"class": "form-control"}),
            "description": Textarea(attrs={"class": "form-control", "rows": 5}),
            "assigned_to": TextInput(attrs={"class": "form-control"}),
        }
    
class EmployeeSearchForm(forms.Form):
    employee_id = forms.IntegerField(
        required=False,
        label="Employee ID"
    )

    badge_no = forms.IntegerField(
        required=False,
        label="Badge Number"
    )

    first_name = forms.CharField(
        required=False,
        max_length=100,
        label="First Name"
    )

    last_name = forms.CharField(
        required=False,
        max_length=100,
        label="Last Name"
    )

    def clean(self):
        cleaned = super().clean()

        if not any(cleaned.values()):
            raise forms.ValidationError(
                "Enter atleast one search criteria"
            )
        
        return cleaned

class EmployeeUpdateForm(forms.ModelForm):

    class Meta:
        model = Employee

        fields = [
            'division',
            'station_unit',
            'phone',
            'email',
        ]

        widgets = {
            'division': Select(attrs={'class':'form-control'}),
            'station_unit': Select(attrs={'class':'form-control'}),
            'phone': TextInput(attrs={'class':'form-control'}),
            'email': EmailInput(attrs={'class':'form-control'}),

        }


