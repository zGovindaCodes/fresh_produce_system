# Moves the Customer model from the sales app into this app WITHOUT losing data.
#
# The table "sales_customer" already exists (created by sales/0001_initial).
# This migration only tells Django that the model now lives in the customer app
# (state only, no database change). The table is renamed in 0002.

import uuid

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("business", "0001_initial"),
        ("sales", "0001_initial"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.CreateModel(
                    name="Customer",
                    fields=[
                        ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                        ("name", models.CharField(max_length=150)),
                        ("phone", models.CharField(blank=True, default="", max_length=20)),
                        ("email", models.EmailField(blank=True, default="", max_length=254)),
                        ("address", models.TextField(blank=True, default="")),
                        ("is_active", models.BooleanField(default=True)),
                        ("created_at", models.DateTimeField(auto_now_add=True)),
                        ("business", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="customers", to="business.business")),
                    ],
                    options={
                        "ordering": ["name"],
                        "db_table": "sales_customer",
                        "constraints": [
                            models.UniqueConstraint(
                                condition=models.Q(("phone__gt", "")),
                                fields=("business", "phone"),
                                name="unique_customer_phone_per_business",
                            )
                        ],
                    },
                ),
            ],
        ),
    ]
