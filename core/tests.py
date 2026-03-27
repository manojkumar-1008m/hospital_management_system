"""Core tests."""

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .constants import AppointmentStatus, BloodGroup, MedicalSpecialty
from .forms import AppointmentForm, DoctorForm, PatientForm
from .models import Appointment, Doctor, Patient, UserAccount
from .services import AppointmentService, DoctorService, PatientService
from .utils import calculate_age, format_datetime_display, format_phone, is_future_datetime


class PatientModelTests(TestCase):
    """Patient model tests."""

    def setUp(self):
        self.patient = Patient.objects.create(
            full_name="Alex Morgan",
            date_of_birth="1990-05-03",
            phone="5551112222",
            email="alex@example.com",
            blood_group=BloodGroup.A_POSITIVE,
        )

    def test_patient_str_representation(self):
        self.assertEqual(str(self.patient), "Alex Morgan")

    def test_patient_repr(self):
        self.assertIn("Alex Morgan", repr(self.patient))
        self.assertIn("Patient", repr(self.patient))

    def test_patient_ordering(self):
        Patient.objects.create(full_name="Zack Wilson", date_of_birth="1995-01-01", phone="5559999999")
        patients = list(Patient.objects.all())
        self.assertEqual(patients[0].full_name, "Alex Morgan")


class DoctorModelTests(TestCase):
    """Doctor model tests."""

    def setUp(self):
        self.doctor = Doctor.objects.create(
            full_name="Dr. Sam Lee",
            specialty=MedicalSpecialty.CARDIOLOGY,
            phone="5554443333",
            email="sam@example.com",
        )

    def test_doctor_str_includes_specialty(self):
        self.assertIn("Cardiology", str(self.doctor))
        self.assertIn("Sam Lee", str(self.doctor))

    def test_doctor_repr(self):
        self.assertIn("Sam Lee", repr(self.doctor))
        self.assertIn("Cardiology", repr(self.doctor))


class AppointmentModelTests(TestCase):
    """Appointment model tests."""

    def setUp(self):
        self.patient = Patient.objects.create(
            full_name="Jordan Kim",
            date_of_birth="1994-02-01",
            phone="5556667777",
            blood_group=BloodGroup.O_NEGATIVE,
        )
        self.doctor = Doctor.objects.create(
            full_name="Dr. Imani Ross",
            specialty=MedicalSpecialty.NEUROLOGY,
            phone="5558889999",
        )

    def test_appointment_validation_rejects_past_time(self):
        appointment = Appointment(
            patient=self.patient,
            doctor=self.doctor,
            scheduled_for=timezone.now() - timezone.timedelta(days=1),
            reason="Follow-up",
        )
        with self.assertRaises(Exception):
            appointment.full_clean()

    def test_appointment_str(self):
        appointment = Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            scheduled_for=timezone.now() + timezone.timedelta(days=1),
            reason="Consultation",
        )
        self.assertIn("Jordan Kim", str(appointment))
        self.assertIn("Dr. Imani Ross", str(appointment))


class PatientServiceTests(TestCase):
    """Patient service tests."""

    def test_create_patient_service(self):
        patient = PatientService.create_patient(
            full_name="Casey Doyle",
            date_of_birth="2001-11-12",
            phone="5557650001",
            email="casey@example.com",
            blood_group=BloodGroup.A_NEGATIVE,
        )
        self.assertTrue(Patient.objects.filter(full_name="Casey Doyle").exists())
        self.assertEqual(patient.blood_group, BloodGroup.A_NEGATIVE)

    def test_patient_summary(self):
        patient = Patient.objects.create(
            full_name="Jamie Ortiz",
            date_of_birth="1987-03-03",
            phone="5551234567",
        )
        summary = PatientService.get_patient_summary(patient)
        self.assertIn("name", summary)
        self.assertIn("age", summary)
        self.assertEqual(summary["name"], "Jamie Ortiz")


class DoctorServiceTests(TestCase):
    """Doctor service tests."""

    def test_create_doctor_service(self):
        doctor = DoctorService.create_doctor(
            full_name="Dr. Ava Cole",
            specialty=MedicalSpecialty.GENERAL,
            phone="5553322114",
        )
        self.assertTrue(Doctor.objects.filter(full_name="Dr. Ava Cole").exists())
        self.assertEqual(doctor.specialty, MedicalSpecialty.GENERAL)

    def test_get_available_doctors(self):
        Doctor.objects.create(full_name="Dr. A", specialty=MedicalSpecialty.CARDIOLOGY, phone="1")
        Doctor.objects.create(full_name="Dr. B", specialty=MedicalSpecialty.NEUROLOGY, phone="2")
        cardio_doctors = DoctorService.get_available_doctors(MedicalSpecialty.CARDIOLOGY)
        self.assertEqual(cardio_doctors.count(), 1)


class AppointmentServiceTests(TestCase):
    """Appointment service tests."""

    def setUp(self):
        self.patient = Patient.objects.create(
            full_name="Test Patient", date_of_birth="1990-01-01", phone="555"
        )
        self.doctor = Doctor.objects.create(
            full_name="Test Doctor", specialty=MedicalSpecialty.GENERAL, phone="555"
        )

    def test_schedule_appointment_service(self):
        future_time = timezone.now() + timezone.timedelta(days=1)
        appointment = AppointmentService.schedule_appointment(
            patient=self.patient,
            doctor=self.doctor,
            scheduled_for=future_time,
            reason="Check-up",
        )
        self.assertEqual(appointment.status, AppointmentStatus.BOOKED)
        self.assertEqual(appointment.reason, "Check-up")

    def test_schedule_appointment_rejects_past(self):
        with self.assertRaises(ValueError):
            AppointmentService.schedule_appointment(
                patient=self.patient,
                doctor=self.doctor,
                scheduled_for=timezone.now() - timezone.timedelta(hours=1),
                reason="Late request",
            )

    def test_complete_appointment(self):
        appointment = Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            scheduled_for=timezone.now() + timezone.timedelta(days=1),
            reason="Consultation",
        )
        completed = AppointmentService.complete_appointment(appointment)
        self.assertEqual(completed.status, AppointmentStatus.COMPLETED)

    def test_cancel_appointment(self):
        appointment = Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            scheduled_for=timezone.now() + timezone.timedelta(days=1),
            reason="Consultation",
        )
        cancelled = AppointmentService.cancel_appointment(appointment)
        self.assertEqual(cancelled.status, AppointmentStatus.CANCELLED)


class PatientFormTests(TestCase):
    """Patient form tests."""

    def test_patient_form_valid(self):
        form = PatientForm(
            data={
                "full_name": "Taylor Chen",
                "date_of_birth": "2000-01-01",
                "phone": "5550001111",
                "email": "taylor@example.com",
                "blood_group": BloodGroup.B_POSITIVE,
            }
        )
        self.assertTrue(form.is_valid())

    def test_patient_form_requires_name(self):
        form = PatientForm(
            data={
                "date_of_birth": "2000-01-01",
                "phone": "5550001111",
                "email": "test@test.com",
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("full_name", form.errors)


class DoctorFormTests(TestCase):
    """Doctor form tests."""

    def test_doctor_form_valid(self):
        form = DoctorForm(
            data={
                "full_name": "Dr. Parker",
                "specialty": MedicalSpecialty.PEDIATRICS,
                "phone": "5551234567",
                "email": "parker@hospital.com",
            }
        )
        self.assertTrue(form.is_valid())


class AppointmentFormTests(TestCase):
    """Appointment form tests."""

    def setUp(self):
        self.patient = Patient.objects.create(
            full_name="Form Patient", date_of_birth="1990-01-01", phone="555"
        )
        self.doctor = Doctor.objects.create(
            full_name="Form Doctor", specialty=MedicalSpecialty.GENERAL, phone="555"
        )

    def test_appointment_form_rejects_past_date(self):
        form = AppointmentForm(
            data={
                "patient": self.patient.id,
                "doctor": self.doctor.id,
                "scheduled_for": (timezone.now() - timezone.timedelta(hours=1)).strftime(
                    "%Y-%m-%dT%H:%M"
                ),
                "reason": "Consultation",
                "notes": "Pain reported",
                "status": AppointmentStatus.BOOKED,
            }
        )
        self.assertFalse(form.is_valid())


class ViewTests(TestCase):
    """View tests."""

    def setUp(self):
        self.patient_user = UserAccount(username="patient1", role=UserAccount.ROLE_PATIENT)
        self.patient_user.set_password("pass1234")
        self.patient_user.save()
        self.patient = Patient.objects.create(
            full_name="Jamie Ortiz",
            date_of_birth="1987-03-03",
            phone="5551234567",
            user_account=self.patient_user,
        )

        self.doctor_user = UserAccount(username="doctor1", role=UserAccount.ROLE_DOCTOR)
        self.doctor_user.set_password("pass1234")
        self.doctor_user.save()
        self.doctor = Doctor.objects.create(
            full_name="Dr. Noor Singh",
            specialty=MedicalSpecialty.PEDIATRICS,
            phone="5557654321",
            user_account=self.doctor_user,
        )

    def login_patient(self):
        return self.client.post(reverse("patient-login"), {"username": "patient1", "password": "pass1234"})

    def login_doctor(self):
        return self.client.post(reverse("doctor-login"), {"username": "doctor1", "password": "pass1234"})

    def test_patient_register_and_login_flow(self):
        register = self.client.post(
            reverse("patient-register"),
            {
                "username": "newpatient",
                "password": "newpass123",
                "full_name": "Casey Patient",
                "date_of_birth": "2000-01-01",
                "phone": "5550011223",
                "email": "casey@example.com",
                "blood_group": BloodGroup.A_POSITIVE,
            },
        )
        self.assertEqual(register.status_code, 302)
        self.client.get(reverse("logout"))
        login = self.client.post(reverse("patient-login"), {"username": "newpatient", "password": "newpass123"})
        self.assertEqual(login.status_code, 302)

    def test_doctor_register_and_login_flow(self):
        register = self.client.post(
            reverse("doctor-register"),
            {
                "username": "newdoctor",
                "password": "newpass123",
                "full_name": "Dr. New",
                "specialty": MedicalSpecialty.CARDIOLOGY,
                "phone": "5553322114",
                "email": "doc@example.com",
            },
        )
        self.assertEqual(register.status_code, 302)
        self.client.get(reverse("logout"))
        login = self.client.post(reverse("doctor-login"), {"username": "newdoctor", "password": "newpass123"})
        self.assertEqual(login.status_code, 302)

    def test_patient_dashboard_requires_login(self):
        response = self.client.get(reverse("patient-dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("patient-login"), response.url)

    def test_patient_dashboard_renders(self):
        self.login_patient()
        response = self.client.get(reverse("patient-dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Patient Flow")

    def test_doctor_dashboard_renders(self):
        self.login_doctor()
        response = self.client.get(reverse("doctor-dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Doctor Flow")

    def test_patient_cannot_access_doctor_dashboard(self):
        self.login_patient()
        response = self.client.get(reverse("doctor-dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_patient_appointment_create_flow(self):
        self.login_patient()
        response = self.client.post(
            reverse("patient-appointment-create"),
            {
                "doctor": self.doctor.id,
                "scheduled_for": (timezone.now() + timezone.timedelta(days=1)).strftime("%Y-%m-%dT%H:%M"),
                "reason": "Routine check",
                "notes": "First visit",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Appointment.objects.count(), 1)

    def test_doctor_updates_appointment_status(self):
        Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            scheduled_for=timezone.now() + timezone.timedelta(days=2),
            reason="Vaccination",
        )
        self.login_doctor()
        appointment = Appointment.objects.first()
        response = self.client.post(
            reverse("doctor-appointment-update", args=[appointment.id, AppointmentStatus.COMPLETED])
        )
        self.assertEqual(response.status_code, 302)
        appointment.refresh_from_db()
        self.assertEqual(appointment.status, AppointmentStatus.COMPLETED)


class UtilityFunctionTests(TestCase):
    """Utility tests."""

    def test_calculate_age(self):
        from datetime import date

        birth_date = date(1990, 5, 3)
        age = calculate_age(birth_date)
        self.assertGreater(age, 30)

    def test_is_future_datetime(self):
        future = timezone.now() + timezone.timedelta(hours=1)
        past = timezone.now() - timezone.timedelta(hours=1)
        self.assertTrue(is_future_datetime(future))
        self.assertFalse(is_future_datetime(past))

    def test_format_datetime_display(self):
        dt = timezone.now()
        formatted = format_datetime_display(dt)
        self.assertIsInstance(formatted, str)
        self.assertGreater(len(formatted), 0)

    def test_format_phone(self):
        formatted = format_phone("5551234567")
        self.assertEqual(formatted, "(555) 123-4567")
