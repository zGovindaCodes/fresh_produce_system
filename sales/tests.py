from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from business.models import Business, BusinessMembership
from .models import Customer


class CustomerCreateViewTests(TestCase):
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
            role=BusinessMembership.role.OWNER,
        )
        self.client.force_login(self.user)
        self.url = reverse("sales:customer_add")

    def test_ajax_create_returns_customer_data(self):
        response = self.client.post(
            self.url,
            {"name": "Alex Customer", "phone": "555-0100", "is_active": "on"},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )

        self.assertEqual(response.status_code, 201)
        payload = response.json()
        customer = Customer.objects.get(business=self.business)
        self.assertEqual(payload, {
            "success": True,
            "id": str(customer.id),
            "name": "Alex Customer",
        })

    def test_ajax_create_returns_validation_error(self):
        response = self.client.post(
            self.url,
            {"name": "", "is_active": "on"},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["success"], False)
        self.assertIn("name", response.json()["error"].lower())
        self.assertFalse(Customer.objects.filter(business=self.business).exists())
