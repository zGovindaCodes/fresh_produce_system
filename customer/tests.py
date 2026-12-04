from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from business.models import Business, BusinessMembership

from .models import Customer


class CustomerViewTests(TestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="owner",
            email="owner@example.com",
            password="test-password",
        )
        self.business = Business.objects.create(name="Fresh Market")
        BusinessMembership.objects.create(
            user=self.user,
            business=self.business,
            role="owner",
        )
        self.client.force_login(self.user)
        self.add_url = reverse("customer:add_customer")

    # --- Add Customer modal (AJAX), used by the POS ---

    def test_ajax_create_returns_customer_data(self):
        response = self.client.post(
            self.add_url,
            {"name": "Alex Customer", "phone": "555-0100", "is_active": "on"},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )

        self.assertEqual(response.status_code, 201)
        customer = Customer.objects.get(business=self.business)
        self.assertEqual(response.json(), {
            "success": True,
            "id": str(customer.id),
            "name": "Alex Customer",
        })

    def test_ajax_create_returns_validation_error(self):
        response = self.client.post(
            self.add_url,
            {"name": "", "is_active": "on"},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["success"], False)
        self.assertIn("name", response.json()["error"].lower())
        self.assertFalse(Customer.objects.filter(business=self.business).exists())

    def test_duplicate_phone_rejected(self):
        Customer.objects.create(business=self.business, name="A", phone="555")
        response = self.client.post(
            self.add_url,
            {"name": "B", "phone": "555", "is_active": "on"},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(response.status_code, 400)

    # --- Customer Management pages ---

    def test_pages_render(self):
        customer = Customer.objects.create(business=self.business, name="Sam")

        for url in (
            reverse("customer:view_customers"),
            self.add_url,
            reverse("customer:edit_customer", args=[customer.id]),
            reverse("dashboard:customer_management_menu"),
        ):
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_edit_and_deactivate(self):
        customer = Customer.objects.create(business=self.business, name="Sam")

        self.client.post(
            reverse("customer:edit_customer", args=[customer.id]),
            {"name": "Samuel", "is_active": "on"},
        )
        customer.refresh_from_db()
        self.assertEqual(customer.name, "Samuel")

        self.client.post(reverse("customer:deactivate_customer", args=[customer.id]))
        customer.refresh_from_db()
        self.assertFalse(customer.is_active)

    def test_other_business_customer_not_visible(self):
        other = Business.objects.create(name="Other")
        customer = Customer.objects.create(business=other, name="Hidden")

        response = self.client.get(reverse("customer:edit_customer", args=[customer.id]))
        self.assertEqual(response.status_code, 404)

    # --- POS reuses the customer app ---

    def test_pos_lists_active_customers_and_includes_modal(self):
        Customer.objects.create(business=self.business, name="Active One")
        Customer.objects.create(business=self.business, name="Gone", is_active=False)

        response = self.client.get(reverse("sales:pos"))

        self.assertContains(response, "Active One")
        self.assertNotContains(response, "Gone")
        self.assertContains(response, 'id="addCustomerForm"')
        self.assertContains(response, self.add_url)
