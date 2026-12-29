
from django.test import TestCase
from django.contrib.auth.models import User, Group
from django.urls import reverse

from apps.citizens.models import CitizenshipApplication, AuditLog


class WardWorkflowSecurityTests(TestCase):

    def setUp(self):
        self.ward_group, _ = Group.objects.get_or_create(
            name="Ward Officers"
        )

        self.ward_user = User.objects.create_user(
            username="test_ward_security",
            password="TestPassword123!"
        )

        self.ward_user.groups.add(self.ward_group)

        self.application = CitizenshipApplication.objects.create(
            citizen=self.create_citizen(),
            full_name="Test Applicant",
            date_of_birth="2000-01-01",
            ward_number=5,
            address="Test Address",
            application_letter="Test application letter",
            status=CitizenshipApplication.Status.SUBMITTED,
        )

        self.client.login(
            username="test_ward_security",
            password="TestPassword123!"
        )

    def create_citizen(self):
        return User.objects.create_user(
            username="test_citizen_security",
            password="TestPassword123!"
        )

    def test_ward_can_approve_submitted_application(self):
        response = self.client.post(
            reverse("ward:review_application", args=[self.application.pk]),
            {"action": "approve", "note": "Documents checked."}
        )

        self.application.refresh_from_db()

        self.assertRedirects(
            response,
            reverse("ward:dashboard")
        )

        self.assertEqual(
            self.application.status,
            CitizenshipApplication.Status.WARD_APPROVED
        )

        self.assertEqual(
            AuditLog.objects.filter(
                application=self.application
            ).count(),
            1
        )

    def test_ward_cannot_review_already_approved_application(self):
        self.application.status = CitizenshipApplication.Status.WARD_APPROVED
        self.application.save()

        response = self.client.post(
            reverse("ward:review_application", args=[self.application.pk]),
            {"action": "reject", "note": "Second review"}
        )

        self.application.refresh_from_db()

        self.assertEqual(
            self.application.status,
            CitizenshipApplication.Status.WARD_APPROVED
        )

        self.assertEqual(
            AuditLog.objects.filter(
                application=self.application
            ).count(),
            0
        )

        self.assertRedirects(
            response,
            reverse("ward:dashboard")
        )

    def test_ward_cannot_change_issued_application(self):
        self.application.status = CitizenshipApplication.Status.CITIZENSHIP_ISSUED
        self.application.save()

        response = self.client.post(
            reverse("ward:review_application", args=[self.application.pk]),
            {"action": "reject", "note": "Invalid second review"}
        )

        self.application.refresh_from_db()

        self.assertEqual(
            self.application.status,
            CitizenshipApplication.Status.CITIZENSHIP_ISSUED
        )

        self.assertEqual(
            AuditLog.objects.filter(
                application=self.application
            ).count(),
            0
        )

        self.assertRedirects(
            response,
            reverse("ward:dashboard")
        )
