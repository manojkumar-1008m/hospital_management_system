# Hospital Management System (Django + MongoDB)

Minimal hospital management app with separate patient and doctor authentication flows.

## Features

- Patient registration and login
- Doctor registration and login
- Patient dashboard with personal appointments
- Patient appointment booking
- Doctor dashboard with assigned appointments
- Doctor actions: mark appointment as completed or cancelled
- MongoDB backend via django-mongodb-backend

## Project Structure

- hospital_management/ project config
- core/models.py domain models (UserAccount, Patient, Doctor, Appointment)
- core/views.py role-based auth and flow views
- core/forms.py auth and appointment forms
- core/urls.py role-specific routes
- core/templates/core/ role-based templates
- core/tests.py test suite

## Setup

```powershell
pip install -r requirements.txt
python manage.py makemigrations core
python manage.py migrate --fake-initial
python manage.py runserver
```

Open: http://127.0.0.1:8000/

## Routes

- Patient register: /auth/patient/register/
- Patient login: /auth/patient/login/
- Patient dashboard: /patient/dashboard/
- Patient appointment booking: /patient/appointments/new/
- Doctor register: /auth/doctor/register/
- Doctor login: /auth/doctor/login/
- Doctor dashboard: /doctor/dashboard/
- Logout: /logout/

## Testing

```powershell
python manage.py test core -v 2
```
