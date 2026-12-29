
import os
import tempfile
from datetime import date
from pathlib import Path

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db.models import F

from PIL import Image, UnidentifiedImageError

from .models import (
    Appointment,
    AppointmentSlot,
    CitizenshipApplication,
    CitizenProfile,
)

from .ocr.document_verifier import verify_document


# =====================================================
# 1. CITIZEN REGISTRATION FORM
# =====================================================

class CitizenRegisterForm(UserCreationForm):

    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password1",
            "password2",
        ]


# =====================================================
# 2. DOCUMENT OCR VALIDATION
# =====================================================

def validate_uploaded_document(uploaded_file, expected_type):

    if not uploaded_file:
        return uploaded_file

    allowed_extensions = [".jpg", ".jpeg", ".png"]
    extension = Path(uploaded_file.name).suffix.lower()

    if extension not in allowed_extensions:
        raise ValidationError(
            "Please upload an image in JPG, JPEG or PNG format."
        )

    temp_path = None

    try:
        uploaded_file.seek(0)

        with tempfile.NamedTemporaryFile(
            suffix=extension,
            delete=False
        ) as temp_file:

            for chunk in uploaded_file.chunks():
                temp_file.write(chunk)

            temp_path = temp_file.name

        with Image.open(temp_path) as image:
            image.verify()

        result = verify_document(temp_path, expected_type)

        if result["status"] != "ACCEPTED":
            raise ValidationError(result["message"])

        return uploaded_file

    except (UnidentifiedImageError, OSError):
        raise ValidationError(
            "Invalid or corrupted image. Please upload a valid document image."
        )

    finally:
        uploaded_file.seek(0)

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


# =====================================================
# 3. CITIZENSHIP APPLICATION FORM
# =====================================================

class CitizenshipApplicationForm(forms.ModelForm):

    class Meta:
        model = CitizenshipApplication

        fields = [
            "full_name",
            "date_of_birth",
            "mother_name",
            "father_name",
            "ward_number",
            "address",
            "application_letter",
            "birth_certificate",
            "mother_citizenship",
            "father_citizenship",
            "parents_marriage_certificate",
            "document",
            "passportsize_photos",
        ]

        labels = {
            "mother_name": "Mother's Full Name",
            "father_name": "Father's Full Name",
            "birth_certificate": "Birth Certificate",
            "mother_citizenship": "Mother's Citizenship Certificate",
            "father_citizenship": "Father's Citizenship Certificate",
            "parents_marriage_certificate": "Parents' Marriage Certificate",
            "passportsize_photos": "Passport-size Photo",
            "document": "Extra Supporting Document",
        }

        help_texts = {
            "parents_marriage_certificate": (
                "Optional: upload your parents' marriage certificate if available."
            ),
            "document": (
                "Optional: upload a migration letter or other supporting document."
            ),
        }

        widgets = {
            "date_of_birth": forms.DateInput(
                attrs={"type": "date"}
            ),

            "application_letter": forms.Textarea(
                attrs={
                    "rows": 8,
                    "placeholder": "Write your application letter here..."
                }
            ),
        }

    # Birth Certificate Validation

    def clean_birth_certificate(self):
        uploaded_file = self.cleaned_data.get("birth_certificate")

        return validate_uploaded_document(
            uploaded_file,
            "birth_certificate"
        )

    # Mother's Citizenship Validation

    def clean_mother_citizenship(self):
        uploaded_file = self.cleaned_data.get("mother_citizenship")

        return validate_uploaded_document(
            uploaded_file,
            "citizenship"
        )

    # Father's Citizenship Validation

    def clean_father_citizenship(self):
        uploaded_file = self.cleaned_data.get("father_citizenship")

        return validate_uploaded_document(
            uploaded_file,
            "citizenship"
        )

    # Parents' Marriage Certificate Validation

    def clean_parents_marriage_certificate(self):
        uploaded_file = self.cleaned_data.get(
            "parents_marriage_certificate"
        )

        return validate_uploaded_document(
            uploaded_file,
            "marriage_certificate"
        )

    # Applicant Age Validation

    def clean_date_of_birth(self):
        dob = self.cleaned_data["date_of_birth"]

        today = date.today()

        age = (
            today.year
            - dob.year
            - (
                (today.month, today.day)
                < (dob.month, dob.day)
            )
        )

        if age < 16:
            raise forms.ValidationError(
                "You must be at least 16 years old to apply for citizenship."
            )

        return dob


# =====================================================
# 4. CITIZEN PROFILE FORM
# =====================================================

class CitizenProfileForm(forms.ModelForm):

    class Meta:
        model = CitizenProfile

        fields = [
            "profile_photo",
            "full_name",
            "phone_number",
            "gender",
            "date_of_birth",
            "address",
            "ward_number",
        ]

        widgets = {
            "date_of_birth": forms.DateInput(
                attrs={"type": "date"}
            ),
        }


# =====================================================
# 5. APPOINTMENT FORM
# =====================================================

class AppointmentForm(forms.ModelForm):

    slot = forms.ModelChoiceField(
        queryset=AppointmentSlot.objects.none(),
        empty_label="Select an Appointment Slot"
    )

    class Meta:
        model = Appointment
        fields = ["slot"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["slot"].queryset = (
            AppointmentSlot.objects.filter(
                is_active=True,
                booked__lt=F("capacity")
            ).order_by("date", "time")
        )
