"""Utility helpers."""

from datetime import datetime

from django.utils import timezone


def calculate_age(date_of_birth):
    """Return age in years."""
    if isinstance(date_of_birth, str):
        date_of_birth = datetime.fromisoformat(date_of_birth).date()

    today = timezone.now().date()
    return today.year - date_of_birth.year - ((today.month, today.day) < (date_of_birth.month, date_of_birth.day))


def is_future_datetime(dt):
    """Check if dt is in the future."""
    return dt > timezone.now()


def format_datetime_display(dt):
    """Format datetime for UI."""
    return dt.strftime("%b %d, %Y %I:%M %p")


def format_phone(phone):
    """Format a 10-digit phone number."""
    digits = "".join(filter(str.isdigit, phone))
    if len(digits) == 10:
        return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
    return phone


def validate_email(email):
    """Basic email check."""
    return "@" in email and "." in email.split("@")[1]
