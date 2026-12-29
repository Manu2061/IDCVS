
from datetime import date, time, timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from apps.citizens.models import (
    Appointment,
    AppointmentSlot,
    CitizenshipApplication,
)


class AppointmentBookingTests(TestCase):

    def setUp(self):
        self.citizen = User.objects.create_user(
            username="appointment_citizen",
            password="TestPassword123!"
        )

        self.application = CitizenshipApplication.objects.create(
            citizen=self.citizen,
            full_name="Test Citizen",
            date_of_birth=date(2000, 1, 1),
            ward_number=5,
            address="Test Address",
            application_letter="Test application letter",
            status=CitizenshipApplication.Status.DAO_APPROVED,
        )

        self.slot = AppointmentSlot.objects.create(
            date=date.today() + timedelta(days=7),
            time=time(10, 0),
            capacity=2,
            booked=0,
            is_active=True,
        )

        self.client.login(
            username="appointment_citizen",
            password="TestPassword123!"
        )

        self.url = reverse(
            "citizens:book_appointment",
            args=[self.application.pk]
        )

    def test_citizen_can_book_appointment(self):
        response = self.client.post(
            self.url,
            {"slot": self.slot.pk}
        )

        self.application.refresh_from_db()
        self.slot.refresh_from_db()

        self.assertRedirects(
            response,
            reverse(
                "citizens:application_detail",
                args=[self.application.pk]
            )
        )

        self.assertTrue(
            Appointment.objects.filter(
                application=self.application
            ).exists()
        )

        appointment = Appointment.objects.get(
            application=self.application
        )

        self.assertEqual(appointment.token_number, 1)

        self.assertEqual(
            self.application.status,
            CitizenshipApplication.Status.APPOINTMENT_BOOKED
        )

        self.assertEqual(self.slot.booked, 1)

    def test_full_slot_cannot_be_booked(self):
        self.slot.booked = self.slot.capacity
        self.slot.save()

        response = self.client.post(
            self.url,
            {"slot": self.slot.pk}
        )

        self.application.refresh_from_db()
        self.slot.refresh_from_db()

        self.assertEqual(response.status_code, 200)

        self.assertFalse(
            Appointment.objects.filter(
                application=self.application
            ).exists()
        )

        self.assertEqual(self.slot.booked, self.slot.capacity)

        self.assertEqual(
            self.application.status,
            CitizenshipApplication.Status.DAO_APPROVED
        )

    def test_duplicate_appointment_is_prevented(self):
        Appointment.objects.create(
            application=self.application,
            slot=self.slot,
            token_number=1,
        )

        self.slot.booked = 1
        self.slot.save()

        response = self.client.post(
            self.url,
            {"slot": self.slot.pk}
        )

        self.slot.refresh_from_db()

        self.assertRedirects(
            response,
            reverse(
                "citizens:application_detail",
                args=[self.application.pk]
            )
        )

        self.assertEqual(
            Appointment.objects.filter(
                application=self.application
            ).count(),
            1
        )

        self.assertEqual(self.slot.booked, 1)

    def test_token_numbers_increase_for_same_slot(self):
        second_application = CitizenshipApplication.objects.create(
            citizen=self.citizen,
            full_name="Second Test Citizen",
            date_of_birth=date(2000, 2, 1),
            ward_number=5,
            address="Second Test Address",
            application_letter="Second test application letter",
            status=CitizenshipApplication.Status.DAO_APPROVED,
        )

        self.client.post(
            self.url,
            {"slot": self.slot.pk}
        )

        second_url = reverse(
            "citizens:book_appointment",
            args=[second_application.pk]
        )

        self.client.post(
            second_url,
            {"slot": self.slot.pk}
        )

        first_appointment = Appointment.objects.get(
            application=self.application
        )

        second_appointment = Appointment.objects.get(
            application=second_application
        )

        self.assertEqual(first_appointment.token_number, 1)
        self.assertEqual(second_appointment.token_number, 2)

        self.slot.refresh_from_db()
        self.assertEqual(self.slot.booked, 2)
