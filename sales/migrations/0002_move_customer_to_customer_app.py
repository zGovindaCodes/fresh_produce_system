# Part of moving Customer from the sales app to the customer app.
#   1. Point Sale.customer at customer.Customer (same table, so no data changes).
#   2. Remove the old sales.Customer model from Django's state only
#      (the table is kept and renamed by customer/0002).

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("customer", "0001_initial"),
        ("sales", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="sale",
            name="customer",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="sales",
                to="customer.customer",
            ),
        ),
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.DeleteModel(name="Customer"),
            ],
        ),
    ]
