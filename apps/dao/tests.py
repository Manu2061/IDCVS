
from django.test import TestCase
from django.contrib.auth.models import User, Group
from django.urls import reverse

from apps.citizens.models import CitizenshipApplication, AuditLog


class DAOWorkflowSecurityTests(TestCase):

    def setUp(self):
        self.dao_group, _ = Group.objects.get_or_create(
            name="DAO Officers"
        )

        self.dao_user = User.objects.create_user(
            username="test_dao_security",
            password="TestPassword123!"
        )

        self.dao_user.groups.add(self.dao_group)

        self.citizen = User.objects.create_user(
            username="test_citizen_dao",
            password="TestPassword123!"
        )

        self.application = CitizenshipApplication.objects.create(
            citizen=self.citizen,
            full_name="Test Applicant",
            date_of_birth="2000-01-01",
            ward_number=5,
            address="Test Address",
            application_letter="Test application letter",
            status=CitizenshipApplication.Status.WARD_APPROVED,
        )

        self.client.login(
            username="test_dao_security",
            password="TestPassword123!"
        )

    def test_dao_can_approve_ward_approved_application(self):
        response = self.client.post(
            reverse(
                "dao:review_application",
                args=[self.application.pk]
            ),
            {
                "action": "approve",
                "note": "Documents verified by DAO."
            }
        )

        self.application.refresh_from_db()

        self.assertRedirects(
            response,
            reverse("dao:dashboard")
        )

        self.assertEqual(
            self.application.status,
            CitizenshipApplication.Status.DAO_APPROVED
        )

        self.assertEqual(
            AuditLog.objects.filter(
                application=self.application,
                action=AuditLog.Action.APPROVED,
            ).count(),
            1
        )

    def test_dao_can_reject_ward_approved_application(self):
        response = self.client.post(
            reverse(
                "dao:review_application",
                args=[self.application.pk]
            ),
            {
                "action": "reject",
                "note": "Required documents are incomplete."
            }
        )

        self.application.refresh_from_db()

        self.assertRedirects(
            response,
            reverse("dao:dashboard")
        )

        self.assertEqual(
            self.application.status,
            CitizenshipApplication.Status.DAO_REJECTED
        )

        self.assertEqual(
            AuditLog.objects.filter(
                application=self.application,
                action=AuditLog.Action.REJECTED,
            ).count(),
            1
        )

    def test_dao_cannot_review_already_approved_application(self):
        self.application.status = CitizenshipApplication.Status.DAO_APPROVED
        self.application.save()

        response = self.client.post(
            reverse(
                "dao:review_application",
                args=[self.application.pk]
            ),
            {
                "action": "reject",
                "note": "Second review attempt."
            }
        )

        self.application.refresh_from_db()

        self.assertRedirects(
            response,
            reverse("dao:dashboard")
        )

        self.assertEqual(
            self.application.status,
            CitizenshipApplication.Status.DAO_APPROVED
        )

        self.assertEqual(
            AuditLog.objects.filter(
                application=self.application
            ).count(),
            0
        )

    def test_dao_cannot_change_issued_application(self):
        self.application.status = CitizenshipApplication.Status.CITIZENSHIP_ISSUED
        self.application.save()

        response = self.client.post(
            reverse(
                "dao:review_application",
                args=[self.application.pk]
            ),
            {
                "action": "reject",
                "note": "Invalid second review."
            }
        )

        self.application.refresh_from_db()

        self.assertRedirects(
            response,
            reverse("dao:dashboard")
        )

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




    def test_dao_can_issue_citizenship_for_appointment_booked_application(self):
        self.application.status = CitizenshipApplication.Status.APPOINTMENT_BOOKED
        self.application.save()

        response = self.client.post(
            reverse(
                "dao:issue_citizenship",
                args=[self.application.pk]
            ),
            {"note": "Citizenship issued after verification."}
        )

        self.application.refresh_from_db()

        self.assertRedirects(
            response,
            reverse("dao:dashboard")
        )

        self.assertEqual(
            self.application.status,
            CitizenshipApplication.Status.CITIZENSHIP_ISSUED
        )

        self.assertEqual(
            AuditLog.objects.filter(
                application=self.application,
                action=AuditLog.Action.ISSUED,
            ).count(),
            1
        )

    def test_dao_cannot_issue_citizenship_twice(self):
        self.application.status = CitizenshipApplication.Status.CITIZENSHIP_ISSUED
        self.application.save()

        response = self.client.post(
            reverse(
                "dao:issue_citizenship",
                args=[self.application.pk]
            ),
            {"note": "Attempt to issue again."}
        )

        self.application.refresh_from_db()

        self.assertRedirects(
            response,
            reverse("dao:dashboard")
        )

        self.assertEqual(
            self.application.status,
            CitizenshipApplication.Status.CITIZENSHIP_ISSUED
        )

        self.assertEqual(
            AuditLog.objects.filter(
                application=self.application,
                action=AuditLog.Action.ISSUED,
            ).count(),
            0
        )
