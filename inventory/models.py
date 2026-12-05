import uuid
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q

from product.models import Product


class InventoryStock(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.OneToOneField(
        Product,
        on_delete=models.PROTECT,
        related_name="inventory_stock",
    )
    quantity_on_hand = models.DecimalField(
        max_digits=14,
        decimal_places=4,
        default=Decimal("0.0000"),
        validators=[MinValueValidator(Decimal("0.0000"))],
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(quantity_on_hand__gte=0),
                name="inventory_stock_quantity_nonnegative",
            )
        ]

    def __str__(self):
        return f"{self.product}: {self.quantity_on_hand}"


class StockMovement(models.Model):
    class MovementType(models.TextChoices):
        RECEIPT = "RECEIPT", "Goods received"
        SPOILAGE = "SPOILAGE", "Spoilage"
        DAMAGED = "DAMAGED", "Damaged goods"
        MISSING = "MISSING", "Missing stock"
        CORRECTION_IN = "CORRECTION_IN", "Stock correction (increase)"
        CORRECTION_OUT = "CORRECTION_OUT", "Stock correction (decrease)"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="stock_movements",
    )
    movement_type = models.CharField(max_length=20, choices=MovementType.choices)
    quantity_change = models.DecimalField(max_digits=14, decimal_places=4)
    quantity_after = models.DecimalField(max_digits=14, decimal_places=4)
    reason = models.CharField(max_length=500, blank=True)
    reference_type = models.CharField(max_length=40, blank=True)
    reference_id = models.UUIDField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="inventory_stock_movements",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=~Q(quantity_change=0),
                name="stock_movement_change_nonzero",
            ),
            models.CheckConstraint(
                condition=Q(quantity_after__gte=0),
                name="stock_movement_balance_nonnegative",
            ),
        ]

    def __str__(self):
        return f"{self.get_movement_type_display()} - {self.product}"

    def clean(self):
        super().clean()
        errors = {}
        if self.quantity_change == 0:
            errors["quantity_change"] = "A stock movement must change the quantity."
        if self.quantity_after is not None and self.quantity_after < 0:
            errors["quantity_after"] = "Stock cannot be negative."
        if errors:
            raise ValidationError(errors)
