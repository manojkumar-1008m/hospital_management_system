from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('auth/patient/register/', views.patient_register, name='patient-register'),
    path('auth/doctor/register/', views.doctor_register, name='doctor-register'),
    path('auth/patient/login/', views.patient_login, name='patient-login'),
    path('auth/doctor/login/', views.doctor_login, name='doctor-login'),
    path('logout/', views.logout_view, name='logout'),
    path('patient/dashboard/', views.patient_dashboard, name='patient-dashboard'),
    path('patient/appointments/new/', views.patient_appointment_create, name='patient-appointment-create'),
    path('doctor/dashboard/', views.doctor_dashboard, name='doctor-dashboard'),
    path(
        'doctor/appointments/<str:appointment_id>/<str:status>/',
        views.doctor_appointment_update,
        name='doctor-appointment-update',
    ),
]
