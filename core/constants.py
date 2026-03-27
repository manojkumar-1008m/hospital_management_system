"""Domain constants."""

class AppointmentStatus:
    """Appointment statuses."""

    BOOKED = "booked"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

    CHOICES = [
        (BOOKED, "Booked"),
        (COMPLETED, "Completed"),
        (CANCELLED, "Cancelled"),
    ]


class BloodGroup:
    """Blood groups."""

    O_POSITIVE = "O+"
    O_NEGATIVE = "O-"
    A_POSITIVE = "A+"
    A_NEGATIVE = "A-"
    B_POSITIVE = "B+"
    B_NEGATIVE = "B-"
    AB_POSITIVE = "AB+"
    AB_NEGATIVE = "AB-"

    CHOICES = [
        (O_POSITIVE, "O+"),
        (O_NEGATIVE, "O-"),
        (A_POSITIVE, "A+"),
        (A_NEGATIVE, "A-"),
        (B_POSITIVE, "B+"),
        (B_NEGATIVE, "B-"),
        (AB_POSITIVE, "AB+"),
        (AB_NEGATIVE, "AB-"),
    ]


class MedicalSpecialty:
    """Medical specialties."""

    CARDIOLOGY = "Cardiology"
    NEUROLOGY = "Neurology"
    PEDIATRICS = "Pediatrics"
    ORTHOPEDICS = "Orthopedics"
    GENERAL = "General Medicine"
    DENTISTRY = "Dentistry"
    DERMATOLOGY = "Dermatology"
    PSYCHIATRY = "Psychiatry"

    CHOICES = [
        (CARDIOLOGY, CARDIOLOGY),
        (NEUROLOGY, NEUROLOGY),
        (PEDIATRICS, PEDIATRICS),
        (ORTHOPEDICS, ORTHOPEDICS),
        (GENERAL, GENERAL),
        (DENTISTRY, DENTISTRY),
        (DERMATOLOGY, DERMATOLOGY),
        (PSYCHIATRY, PSYCHIATRY),
    ]
