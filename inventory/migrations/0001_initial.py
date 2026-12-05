import decimal
import uuid

import django.conf
import django.core.validators
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("product", "0007_alter_product_unit_of_measure"),
        migrations.swappable_dependency(django.conf.settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="InventoryStock",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        default=uuid.uuid4,
                        editable=False,
                        primary_key=True,
                        serialize=False,
                    ),
                ),
                (
                    "quantity_on_hand",
                    models.DecimalField(
                        decimal_places=4,
                        default=decimal.Decimal("0.0000"),
                        max_digits=14,
                        validators=[
                            django.core.validators.MinValueValidator(
                                decimal.Decimal("0.0000")
                            )
                        ],
                    ),
                ),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "product",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="inventory_stock",
                        to="product.product",
                    ),
                ),
            ],
            options={
                "constraints": [
                    models.CheckConstraint(
                        condition=models.Q(("quantity_on_hand__gte", 0)),
                        name="inventory_stock_quantity_nonnegative",
                    )
                ]
            },
        ),
        migrations.CreateModel(
            name="StockMovement",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        default=uuid.uuid4,
                        editable=False,
                        primary_key=True,
                        serialize=False,
                    ),
                ),
                (
                    "movement_type",
                    models.CharField(
                        choices=[
                            ("RECEIPT", "Goods received"),
                            ("SPOILAGE", "Spoilage"),
                            ("DAMAGED", "Damaged goods"),
                            ("MISSING", "Missing stock"),
                            ("CORRECTION_IN", "Stock correction (increase)"),
                            ("CORRECTION_OUT", "Stock correction (decrease)"),
                        ],
                        max_length=20,
                    ),
                ),
                ("quantity_change", models.DecimalField(decimal_places=4, max_digits=14)),
                ("quantity_after", models.DecimalField(decimal_places=4, max_digits=14)),
                ("reason", models.CharField(blank=True, max_length=500)),
                ("reference_type", models.CharField(blank=True, max_length=40)),
                ("reference_id", models.UUIDField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "created_by",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="inventory_stock_movements",
                        to=django.conf.settings.AUTH_USER_MODEL,
                    ),
                ),
                (
                    "product",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="stock_movements",
                        to="product.product",
                    ),
                ),
            ],
            options={
                "ordering": ["-created_at"],
                "constraints": [
                    models.CheckConstraint(
                        condition=models.Q(
                            ("quantity_change", 0),
                            _negated=True,
                        ),
                        name="stock_movement_change_nonzero",
                    ),
                    models.CheckConstraint(
                        condition=models.Q(("quantity_after__gte", 0)),
                        name="stock_movement_balance_nonnegative",
                    ),
                ],
            },
        ),
    ]
