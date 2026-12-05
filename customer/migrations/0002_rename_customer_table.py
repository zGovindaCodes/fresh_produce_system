# Last step of moving Customer out of the sales app:
# rename the table "sales_customer" -> "customer_customer" (data is kept).

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("customer", "0001_initial"),
        ("sales", "0002_move_customer_to_customer_app"),
    ]

    operations = [
        migrations.AlterModelTable(name="customer", table=None),
    ]
