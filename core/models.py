"""Core data models."""

from django.contrib.auth.hashers import check_password, make_password
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from .constants import AppointmentStatus, BloodGroup, MedicalSpecialty


class Patient(models.Model):
    """Patient record."""

    full_name = models.CharField(max_length=120)
    date_of_birth = models.DateField()
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    blood_group = models.CharField(
        max_length=8,
        choices=BloodGroup.CHOICES,
        blank=True,
    )
    user_account = models.OneToOneField(
        "UserAccount",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="patient_profile",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["full_name"]

    def __str__(self):
        return self.full_name

    def __repr__(self):
        return f"<Patient: {self.full_name} ({self.id})>"


class Doctor(models.Model):
    """Doctor record."""

    full_name = models.CharField(max_length=120)
    specialty = models.CharField(
        max_length=100,
        choices=MedicalSpecialty.CHOICES,
    )
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    user_account = models.OneToOneField(
        "UserAccount",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="doctor_profile",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["full_name"]

    def __str__(self):
        return f"{self.full_name} ({self.specialty})"

    def __repr__(self):
        return f"<Doctor: {self.full_name} - {self.specialty} ({self.id})>"


class Appointment(models.Model):
    """Appointment record."""

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="appointments",
    )
    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name="appointments",
    )
    scheduled_for = models.DateTimeField()
    reason = models.CharField(max_length=255)
    notes = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=AppointmentStatus.CHOICES,
        default=AppointmentStatus.BOOKED,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["scheduled_for"]
        indexes = [
            models.Index(fields=["status", "scheduled_for"]),
            models.Index(fields=["patient", "scheduled_for"]),
        ]

    def clean(self):
        if self.scheduled_for and self.scheduled_for < timezone.now():
            raise ValidationError(
                {"scheduled_for": "Appointment time must be in the future."}
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.patient.full_name} with {self.doctor.full_name} on {self.scheduled_for.date()}"

    def __repr__(self):
        return f"<Appointment: {self.patient.full_name} → {self.doctor.full_name} ({self.status}) ({self.id})>"


class UserAccount(models.Model):
    """Simple app-level user account."""

    ROLE_PATIENT = "patient"
    ROLE_DOCTOR = "doctor"
    ROLE_CHOICES = [
        (ROLE_PATIENT, "Patient"),
        (ROLE_DOCTOR, "Doctor"),
    ]

    username = models.CharField(max_length=64, unique=True)
    password_hash = models.CharField(max_length=255)
    role = models.CharField(max_length=16, choices=ROLE_CHOICES, default=ROLE_PATIENT)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["username"]

    def __str__(self):
        return self.username

    def set_password(self, raw_password):
        self.password_hash = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password_hash)
