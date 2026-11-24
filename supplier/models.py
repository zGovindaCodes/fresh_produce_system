import uuid

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import models
from business.models import Business

class Supplier(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    business = models.ForeignKey(
        Business,
        on_delete=models.CASCADE,
        related_name="business_supplier",
    )
    name = models.CharField(max_length=150)
    phone = models.CharField(max_length=11, default="+592xxxxxxx")
    email = models.CharField(max_length=150, default="")
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["business", "name"],
                name="unique_supplier_per_business",
            )
        ]

    def __init__(self, *args, business_id=None, **kwargs):
        if business_id is not None:
            kwargs["business"] = business_id
        super().__init__(*args, **kwargs)

    def clean(self):
        super().clean()

        if self.name:
            self.name = self.name.strip()
        if self.phone:
            self.phone = self.phone.strip()
        if self.email:
            self.email = self.email.strip()

        errors = {}

        if not self.name:
            errors["name"] = "Supplier name is required."

        if self.email:
            try:
                validate_email(self.email)
            except ValidationError:
                errors["email"] = "Enter a valid email address."

        if errors:
            raise ValidationError(errors)

    def get_purchase_history(self):
        return []

    def deactivate(self):
        self.is_active = False
        self.save(update_fields=["is_active"])

    def activate(self):
        self.is_active = True
        self.save(update_fields=["is_active"])

    def __str__(self):
        return self.name