"""Core forms."""

from django import forms

from .constants import AppointmentStatus, BloodGroup, MedicalSpecialty
from .models import Appointment, Doctor, Patient


class DateInput(forms.DateInput):
    input_type = "date"


class DateTimeInput(forms.DateTimeInput):
    input_type = "datetime-local"

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("format", "%Y-%m-%dT%H:%M")
        super().__init__(*args, **kwargs)


class PatientForm(forms.ModelForm):
    """Patient form."""

    blood_group = forms.ChoiceField(
        choices=[("", "Select blood group")] + list(BloodGroup.CHOICES),
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = Patient
        fields = ["full_name", "date_of_birth", "phone", "email", "blood_group"]
        widgets = {
            "date_of_birth": DateInput(),
            "full_name": forms.TextInput(
                attrs={"placeholder": "First and last name", "class": "form-input"}
            ),
            "phone": forms.TextInput(attrs={"placeholder": "555-123-4567", "class": "form-input"}),
            "email": forms.EmailInput(
                attrs={"placeholder": "patient@example.com", "class": "form-input"}
            ),
        }


class DoctorForm(forms.ModelForm):
    """Doctor form."""

    specialty = forms.ChoiceField(
        choices=[("", "Select specialty")] + list(MedicalSpecialty.CHOICES),
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = Doctor
        fields = ["full_name", "specialty", "phone", "email"]
        widgets = {
            "full_name": forms.TextInput(
                attrs={"placeholder": "Dr. Jane Smith", "class": "form-input"}
            ),
            "phone": forms.TextInput(attrs={"placeholder": "555-555-5555", "class": "form-input"}),
            "email": forms.EmailInput(
                attrs={"placeholder": "doctor@hospital.com", "class": "form-input"}
            ),
        }


class AppointmentForm(forms.ModelForm):
    """Appointment form."""

    status = forms.ChoiceField(
        choices=AppointmentStatus.CHOICES,
        initial=AppointmentStatus.BOOKED,
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = Appointment
        fields = ["patient", "doctor", "scheduled_for", "reason", "notes", "status"]
        widgets = {
            "scheduled_for": DateTimeInput(),
            "patient": forms.Select(attrs={"class": "form-select"}),
            "doctor": forms.Select(attrs={"class": "form-select"}),
            "reason": forms.TextInput(
                attrs={"placeholder": "Chief complaint or reason for visit", "class": "form-input"}
            ),
            "notes": forms.Textarea(
                attrs={"placeholder": "Additional notes (optional)", "rows": 3, "class": "form-textarea"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["scheduled_for"].input_formats = ["%Y-%m-%dT%H:%M"]
        self.fields["patient"].queryset = Patient.objects.all().order_by("full_name")
        self.fields["doctor"].queryset = Doctor.objects.all().order_by("full_name")


class PatientRegisterForm(forms.ModelForm):
    """Patient registration form."""

    username = forms.CharField(max_length=64)
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = Patient
        fields = ["username", "password", "full_name", "date_of_birth", "phone", "email", "blood_group"]
        widgets = {
            "date_of_birth": DateInput(),
        }


class DoctorRegisterForm(forms.ModelForm):
    """Doctor registration form."""

    username = forms.CharField(max_length=64)
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = Doctor
        fields = ["username", "password", "full_name", "specialty", "phone", "email"]


class RoleLoginForm(forms.Form):
    """Role login form."""

    username = forms.CharField(max_length=64)
    password = forms.CharField(widget=forms.PasswordInput)


class PatientAppointmentForm(forms.ModelForm):
    """Patient appointment form."""

    class Meta:
        model = Appointment
        fields = ["doctor", "scheduled_for", "reason", "notes"]
        widgets = {
            "scheduled_for": DateTimeInput(),
            "doctor": forms.Select(attrs={"class": "form-select"}),
            "reason": forms.TextInput(attrs={"class": "form-input"}),
            "notes": forms.Textarea(attrs={"rows": 3, "class": "form-textarea"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["scheduled_for"].input_formats = ["%Y-%m-%dT%H:%M"]
        self.fields["doctor"].queryset = Doctor.objects.all().order_by("full_name")
