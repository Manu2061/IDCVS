
from pathlib import Path

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from .forms import CitizenshipApplicationForm


BASE_DIR = Path(__file__).resolve().parent
TEST_IMAGES = BASE_DIR / "ocr" / "test_images"


def load_test_file(relative_path):
    file_path = TEST_IMAGES / relative_path

    content_type = (
        "image/png"
        if file_path.suffix.lower() == ".png"
        else "image/jpeg"
    )

    with open(file_path, "rb") as file:
        return SimpleUploadedFile(
            name=file_path.name,
            content=file.read(),
            content_type=content_type,
        )


class OCRFormValidationTest(TestCase):

    def test_birth_certificate_uploads(self):

        test_cases = [
            (
                "Correct birth certificate",
                "birth_certificate/birth_test1.jpeg",
                True,
            ),
            (
                "Wrong citizenship document",
                "citizenship/citizenship1.jpeg",
                False,
            ),
            (
                "Random image",
                "wrong_documents/random_image.png",
                False,
            ),
        ]

        for description, image_path, expected_valid in test_cases:

            with self.subTest(description=description):

                files = {
                    "birth_certificate": load_test_file(image_path),
                    "mother_citizenship": load_test_file(
                        "citizenship/citizenship1.jpeg"
                    ),
                    "father_citizenship": load_test_file(
                        "citizenship/citizenship2.jpeg"
                    ),
                    "passportsize_photos": load_test_file(
                        "wrong_documents/random_image.png"
                    ),
                }

                form = CitizenshipApplicationForm(
                    data={
                        "full_name": "Test Applicant",
                        "date_of_birth": "2000-01-01",
                        "ward_number": "1",
                        "address": "Test Address",
                        "application_letter": "Test application",
                    },
                    files=files,
                )

                is_valid = form.is_valid()

                print(f"\nTest: {description}")
                print(f"Expected valid: {expected_valid}")
                print(f"Actual valid: {is_valid}")
                print(f"Errors: {form.errors.as_text()}")

                self.assertEqual(is_valid, expected_valid)
