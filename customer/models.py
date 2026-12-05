import uuid

from django.core.exceptions import ValidationError
from django.db import models

from business.models import Business


class Customer(models.Model):
    """
    A customer that belongs to one business.

    Managed from the Customer Management menu, and reused by the POS
    (sales app) to select or quickly add a customer during a sale.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Every customer belongs to exactly one business
    business = models.ForeignKey(
        Business,
        on_delete=models.CASCADE,
        related_name="customers",
    )

    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20, blank=True, default="")
    email = models.EmailField(blank=True, default="")
    address = models.TextField(blank=True, default="")

    # Customers are deactivated instead of deleted,
    # because old sales still point to them
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            # A phone number can only be used once per business
            # (empty phone numbers are allowed more than once)
            models.UniqueConstraint(
                fields=["business", "phone"],
                condition=models.Q(phone__gt=""),
                name="unique_customer_phone_per_business",
            )
        ]
        ordering = ["name"]

    def clean(self):
        super().clean()

        # Remove extra spaces before saving
        self.name = self.name.strip()
        self.phone = self.phone.strip()
        self.email = self.email.strip()

        if not self.name:
            raise ValidationError({"name": "Customer name is required."})

    def deactivate(self):
        self.is_active = False
        self.save(update_fields=["is_active"])

    def __str__(self):
        return self.name
