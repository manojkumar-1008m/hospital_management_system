"""Core views."""

import logging
from functools import wraps
 
from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.shortcuts import redirect, render

from .constants import AppointmentStatus
from .forms import (
    DoctorRegisterForm,
    PatientAppointmentForm,
    PatientRegisterForm,
    RoleLoginForm,
)
from .models import Appointment, Doctor, Patient, UserAccount
from .services import AppointmentService

logger = logging.getLogger(__name__)


def require_role(role):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            user = _current_user(request)
            if not user:
                return redirect("patient-login")
            if user.role != role:
                return redirect("home")
            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


def _login_user(request, user):
    request.session["user_id"] = str(user.id)
    request.session["username"] = user.username
    request.session["role"] = user.role


def _current_user(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    return UserAccount.objects.filter(id=user_id).first()


def home(request):
    user = _current_user(request)
    if not user:
        return redirect("patient-login")
    if user.role == UserAccount.ROLE_DOCTOR:
        return redirect("doctor-dashboard")
    return redirect("patient-dashboard")


def patient_register(request):
    if request.method == "POST":
        form = PatientRegisterForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"].strip()
            password = form.cleaned_data["password"]
            if UserAccount.objects.filter(username=username).exists():
                messages.error(request, "Username already exists.")
            else:
                user = UserAccount(username=username, role=UserAccount.ROLE_PATIENT)
                user.set_password(password)
                user.save()
                patient = form.save(commit=False)
                patient.user_account = user
                patient.save()
                _login_user(request, user)
                messages.success(request, "Patient account created.")
                return redirect("patient-dashboard")
    else:
        form = PatientRegisterForm()
    return render(request, "core/patient_register.html", {"form": form})


def doctor_register(request):
    if request.method == "POST":
        form = DoctorRegisterForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"].strip()
            password = form.cleaned_data["password"]
            if UserAccount.objects.filter(username=username).exists():
                messages.error(request, "Username already exists.")
            else:
                user = UserAccount(username=username, role=UserAccount.ROLE_DOCTOR)
                user.set_password(password)
                user.save()
                doctor = form.save(commit=False)
                doctor.user_account = user
                doctor.save()
                _login_user(request, user)
                messages.success(request, "Doctor account created.")
                return redirect("doctor-dashboard")
    else:
        form = DoctorRegisterForm()
    return render(request, "core/doctor_register.html", {"form": form})


def patient_login(request):
    if request.method == "POST":
        form = RoleLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"].strip()
            password = form.cleaned_data["password"]
            user = UserAccount.objects.filter(username=username, role=UserAccount.ROLE_PATIENT).first()
            if user and user.check_password(password):
                _login_user(request, user)
                return redirect("patient-dashboard")
            messages.error(request, "Invalid patient credentials.")
    else:
        form = RoleLoginForm()
    return render(request, "core/patient_login.html", {"form": form})


def doctor_login(request):
    if request.method == "POST":
        form = RoleLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"].strip()
            password = form.cleaned_data["password"]
            user = UserAccount.objects.filter(username=username, role=UserAccount.ROLE_DOCTOR).first()
            if user and user.check_password(password):
                _login_user(request, user)
                return redirect("doctor-dashboard")
            messages.error(request, "Invalid doctor credentials.")
    else:
        form = RoleLoginForm()
    return render(request, "core/doctor_login.html", {"form": form})


def logout_view(request):
    request.session.flush()
    return redirect("patient-login")


@require_role(UserAccount.ROLE_PATIENT)
def patient_dashboard(request):
    user = _current_user(request)
    patient = Patient.objects.filter(user_account=user).first()
    appointments = []
    if patient:
        appointments = (
            Appointment.objects.select_related("doctor")
            .filter(patient=patient)
            .order_by("scheduled_for")[:10]
        )
    return render(
        request,
        "core/patient_dashboard.html",
        {
            "patient": patient,
            "appointments": appointments,
        },
    )


@require_role(UserAccount.ROLE_DOCTOR)
def doctor_dashboard(request):
    user = _current_user(request)
    doctor = Doctor.objects.filter(user_account=user).first()
    appointments = []
    if doctor:
        appointments = (
            Appointment.objects.select_related("patient")
            .filter(doctor=doctor)
            .order_by("scheduled_for")[:20]
        )
    return render(
        request,
        "core/doctor_dashboard.html",
        {
            "doctor": doctor,
            "appointments": appointments,
        },
    )


@require_role(UserAccount.ROLE_PATIENT)
def patient_appointment_create(request):
    user = _current_user(request)
    patient = Patient.objects.filter(user_account=user).first()
    if not patient:
        messages.error(request, "Patient profile not found.")
        return redirect("patient-dashboard")

    if request.method == "POST":
        form = PatientAppointmentForm(request.POST)
        if form.is_valid():
            try:
                AppointmentService.schedule_appointment(
                    patient=patient,
                    doctor=form.cleaned_data["doctor"],
                    scheduled_for=form.cleaned_data["scheduled_for"],
                    reason=form.cleaned_data["reason"],
                    notes=form.cleaned_data.get("notes", ""),
                )
                messages.success(request, "Appointment scheduled.")
                return redirect("patient-dashboard")
            except Exception as e:
                logger.error(f"Patient appointment error: {str(e)}")
                messages.error(request, "Could not schedule appointment.")
    else:
        form = PatientAppointmentForm()

    return render(request, "core/patient_appointment_form.html", {"form": form})


@require_role(UserAccount.ROLE_DOCTOR)
def doctor_appointment_update(request, appointment_id, status):
    if status not in [AppointmentStatus.COMPLETED, AppointmentStatus.CANCELLED]:
        messages.error(request, "Invalid status.")
        return redirect("doctor-dashboard")

    user = _current_user(request)
    doctor = Doctor.objects.filter(user_account=user).first()
    if not doctor:
        messages.error(request, "Doctor profile not found.")
        return redirect("doctor-dashboard")

    appointment = get_object_or_404(Appointment, id=appointment_id, doctor=doctor)
    if request.method == "POST":
        if status == AppointmentStatus.COMPLETED:
            AppointmentService.complete_appointment(appointment)
            messages.success(request, "Appointment marked completed.")
        else:
            AppointmentService.cancel_appointment(appointment)
            messages.success(request, "Appointment cancelled.")
    return redirect("doctor-dashboard")
