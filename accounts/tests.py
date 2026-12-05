from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from business.models import Business, BusinessMembership


class AccountsViewTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.owner = User.objects.create_user(
            username="owner",
            email="owner@example.com",
            password="test-password",
        )
        self.business = Business.objects.create(name="Fresh Market")
        BusinessMembership.objects.create(
            user=self.owner,
            business=self.business,
            role="owner",
        )
        self.target = User.objects.create_user(
            username="cashier",
            email="cashier@example.com",
            password="test-password",
            first_name="Alex",
        )
        self.member = BusinessMembership.objects.create(
            user=self.target,
            business=self.business,
            role="cashier",
        )
        self.client.force_login(self.owner)

    def test_edit_user_updates_account_and_membership(self):
        response = self.client.post(
            reverse("accounts:edit_user", args=[self.member.id]),
            {
                "first_name": "Jordan",
                "last_name": "Lee",
                "username": "cashier-updated",
                "email": "cashier-updated@example.com",
                "phone_number": "555-0100",
                "role": "manager",
            },
        )

        self.assertRedirects(response, reverse("accounts:view_users"))
        self.target.refresh_from_db()
        self.member.refresh_from_db()
        self.assertEqual(self.target.username, "cashier-updated")
        self.assertEqual(self.target.first_name, "Jordan")
        self.assertEqual(self.target.phone_number, "555-0100")
        self.assertEqual(self.member.role, "manager")

    def test_deactivate_user_marks_membership_inactive(self):
        response = self.client.post(
            reverse("accounts:deactivate_user", args=[self.member.id])
        )

        self.assertRedirects(response, reverse("accounts:view_users"))
        self.member.refresh_from_db()
        self.assertFalse(self.member.is_active)

    def test_owner_cannot_be_deactivated(self):
        owner_member = BusinessMembership.objects.get(user=self.owner)
        response = self.client.post(
            reverse("accounts:deactivate_user", args=[owner_member.id])
        )

        self.assertRedirects(response, reverse("accounts:view_users"))
        owner_member.refresh_from_db()
        self.assertTrue(owner_member.is_active)
