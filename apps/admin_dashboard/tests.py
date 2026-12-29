
from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse


class AdminDashboardAccessTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.citizen = User.objects.create_user(
            username="test_citizen",
            password="TestPass@123"
        )

        cls.ward_group = Group.objects.create(name="Ward Officers")
        cls.dao_group = Group.objects.create(name="DAO Officers")
        cls.admin_group = Group.objects.create(name="System Admins")

        cls.ward_officer = User.objects.create_user(
            username="test_ward",
            password="TestPass@123"
        )
        cls.ward_officer.groups.add(cls.ward_group)

        cls.dao_officer = User.objects.create_user(
            username="test_dao",
            password="TestPass@123"
        )
        cls.dao_officer.groups.add(cls.dao_group)

        cls.system_admin = User.objects.create_user(
            username="test_admin",
            password="TestPass@123",
            is_staff=True
        )
        cls.system_admin.groups.add(cls.admin_group)

    def test_anonymous_user_redirected_to_login(self):
        response = self.client.get(
            reverse("admin_dashboard:audit_history")
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn("/system-admin/login/", response.url)

    def test_citizen_cannot_access_audit_history(self):
        self.client.force_login(self.citizen)

        response = self.client.get(
            reverse("admin_dashboard:audit_history")
        )

        self.assertEqual(response.status_code, 302)

    def test_ward_officer_cannot_access_audit_history(self):
        self.client.force_login(self.ward_officer)

        response = self.client.get(
            reverse("admin_dashboard:audit_history")
        )

        self.assertEqual(response.status_code, 302)

    def test_dao_officer_cannot_access_audit_history(self):
        self.client.force_login(self.dao_officer)

        response = self.client.get(
            reverse("admin_dashboard:audit_history")
        )

        self.assertEqual(response.status_code, 302)

    def test_system_admin_can_access_audit_history(self):
        self.client.force_login(self.system_admin)

        response = self.client.get(
            reverse("admin_dashboard:audit_history")
        )

        self.assertEqual(response.status_code, 200)
