"""Business services."""

from django.utils import timezone

from .constants import AppointmentStatus
from .models import Appointment, Doctor, Patient
from .utils import calculate_age


class PatientService:
    """Patient operations."""

    @staticmethod
    def create_patient(full_name, date_of_birth, phone, email="", blood_group=""):
        patient = Patient.objects.create(
            full_name=full_name,
            date_of_birth=date_of_birth,
            phone=phone,
            email=email,
            blood_group=blood_group,
        )
        return patient

    @staticmethod
    def get_patient_summary(patient):
        age = calculate_age(patient.date_of_birth)
        upcoming_count = patient.appointments.filter(
            status=AppointmentStatus.BOOKED, scheduled_for__gte=timezone.now()
        ).count()
        return {
            "id": str(patient.id),
            "name": patient.full_name,
            "age": age,
            "phone": patient.phone,
            "upcoming_appointments": upcoming_count,
        }


class DoctorService:
    """Doctor operations."""

    @staticmethod
    def create_doctor(full_name, specialty, phone, email=""):
        doctor = Doctor.objects.create(
            full_name=full_name,
            specialty=specialty,
            phone=phone,
            email=email,
        )
        return doctor

    @staticmethod
    def get_available_doctors(specialty=None):
        doctors = Doctor.objects.all()
        if specialty:
            doctors = doctors.filter(specialty=specialty)
        return doctors


class AppointmentService:
    """Appointment operations."""

    @staticmethod
    def schedule_appointment(patient, doctor, scheduled_for, reason, notes=""):
        if scheduled_for < timezone.now():
            raise ValueError("Appointment time must be in the future.")

        appointment = Appointment.objects.create(
            patient=patient,
            doctor=doctor,
            scheduled_for=scheduled_for,
            reason=reason,
            notes=notes,
            status=AppointmentStatus.BOOKED,
        )
        return appointment

    @staticmethod
    def get_upcoming_appointments(limit=10):
        return (
            Appointment.objects.select_related("patient", "doctor")
            .filter(status=AppointmentStatus.BOOKED, scheduled_for__gte=timezone.now())
            .order_by("scheduled_for")[:limit]
        )

    @staticmethod
    def complete_appointment(appointment, completion_notes=""):
        appointment.status = AppointmentStatus.COMPLETED
        if completion_notes:
            appointment.notes = completion_notes
        appointment.save()
        return appointment

    @staticmethod
    def cancel_appointment(appointment, cancellation_reason=""):
        appointment.status = AppointmentStatus.CANCELLED
        if cancellation_reason:
            appointment.notes = f"Cancelled: {cancellation_reason}"
        appointment.save()
        return appointment
