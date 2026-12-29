
from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from apps.citizens.models import CitizenshipApplication


class CitizenApplicationOwnershipTests(TestCase):

    def setUp(self):
        self.citizen_one = User.objects.create_user(
            username="citizen_one",
            password="TestPassword123!"
        )

        self.citizen_two = User.objects.create_user(
            username="citizen_two",
            password="TestPassword123!"
        )

        self.application = CitizenshipApplication.objects.create(
            citizen=self.citizen_one,
            full_name="Citizen One",
            date_of_birth="2000-01-01",
            ward_number=5,
            address="Test Address",
            application_letter="Test application letter",
            status=CitizenshipApplication.Status.DAO_APPROVED,
        )

    def test_owner_can_view_own_application(self):
        self.client.login(
            username="citizen_one",
            password="TestPassword123!"
        )

        response = self.client.get(
            reverse(
                "citizens:application_detail",
                args=[self.application.pk]
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_other_citizen_cannot_view_application(self):
        self.client.login(
            username="citizen_two",
            password="TestPassword123!"
        )

        response = self.client.get(
            reverse(
                "citizens:application_detail",
                args=[self.application.pk]
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_other_citizen_cannot_open_appointment_booking(self):
        self.client.login(
            username="citizen_two",
            password="TestPassword123!"
        )

        response = self.client.get(
            reverse(
                "citizens:book_appointment",
                args=[self.application.pk]
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_other_citizen_cannot_book_appointment(self):
        self.client.login(
            username="citizen_two",
            password="TestPassword123!"
        )

        response = self.client.post(
            reverse(
                "citizens:book_appointment",
                args=[self.application.pk]
            ),
            {}
        )

        self.application.refresh_from_db()

        self.assertEqual(response.status_code, 404)

        self.assertEqual(
            self.application.status,
            CitizenshipApplication.Status.DAO_APPROVED
        )

        self.assertFalse(
            hasattr(self.application, "appointment")
        )
