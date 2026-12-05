from django.db import models
from django.core.exceptions import ValidationError
from decimal import Decimal
import uuid
from business.models import Business
from supplier.models import Supplier
from product.models import Product
from accounts.models import User
from django.conf import settings
from django.db.models import Q, F, Sum


class PurchaseOrder(models.Model):

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        ORDERED = "ORDERED", "Ordered"
        PARTIAL = "PARTIAL", "Partially Received"
        RECEIVED = "RECEIVED", "Received"
        CANCELLED = "CANCELLED", "Cancelled"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    business = models.ForeignKey(Business, on_delete=models.PROTECT, related_name="purchase_order")
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name="purchase_order")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    total_amount = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal(0.00))
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name="created_purchase_orders")
    created_at = models.DateTimeField(auto_now_add=True)
    ordered_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    # def __init__(self, business=None, created_by=None, *args, **kwargs):
    #     super().__init__(*args, **kwargs)
    #     self.business = business
    #     self.created_by = created_by


    def calculate_total(self):
        total = sum(
            (item.line_total() for item in self.items.all()),
            Decimal("0.00"),
        )
        return total

    
    def clean(self):
        super().clean()

        if self.supplier_id and self.business_id:
            if self.supplier.business_id != self.business_id:
                raise ValidationError({
                    "supplier": "Supplier must belong to this business."
                })

    def __str__(self): #return po id
        return f"PO-{self.id}"



class PurchaseOrderItem(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.ForeignKey(PurchaseOrder, on_delete=models.PROTECT, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="purchase_order_items")
    quantity_ordered = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))
    quantity_received = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))
    unit_cost = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(quantity_ordered__gt=0),
                name="po_item_positive_quantity"
            ),
            models.CheckConstraint(
                condition=Q(quantity_received__gte=0),
                name="po_item_nonnegative_received"
            ),
            models.CheckConstraint(
                condition=Q(
                    quantity_received__lte=F("quantity_ordered")
                ),
                name="po_item_received_within_ordered"
            ),
            models.CheckConstraint(
                condition=Q(unit_cost__gte=0),
                name="po_item_nonnegative_cost"
            ),
            models.UniqueConstraint(
                fields=["order_id", "product_id"],
                name="unique_product_per_purchase_order"
            )
        ]
    
    
    def clean(self):
        super().clean()

        if self.order_id and self.product_id:
            if self.product.business_id != self.order.business_id:
                raise ValidationError({
                    "product": "Product must belong to this business."
                })

        if (
            self.quantity_received is not None
            and self.quantity_ordered is not None
            and self.quantity_received > self.quantity_ordered
        ):
            raise ValidationError({
                "quantity_received":
                    "Received quantity cannot exceed ordered quantity."
            })

    def line_total(self):
        return (
            self.quantity_ordered * self.unit_cost
        ).quantize(Decimal("0.01"))

    def remaining_quantity(self):
        return self.quantity_ordered - self.quantity_received

    def __str__(self):
        return f"{self.product} - {self.quantity_ordered}"


class GoodsReceipt(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.ForeignKey(PurchaseOrder, on_delete=models.PROTECT, related_name="order")
    received_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name="received_by")
    received_at = models.DateTimeField(auto_now_add=True)
    note = models.TextField(blank=True, default="")

    def clean(self):
        super().clean()

        if self.order_id:
            if self.order.status not in [
                PurchaseOrder.Status.ORDERED,
                PurchaseOrder.Status.PARTIAL
            ]:
                raise ValidationError({
                    "order": "This order cannot receive goods."
                })
            

    def get_total_received_units(self):
        return self.goods_receipt.aggregate(
            total=Sum("quantity_received")
        )["total"] or Decimal("0.000")

    def get_total_cost(self):
        return sum(
            (item.line_cost() for item in self.goods_receipt.all()),
            Decimal("0.00")
        )

    def __str__(self):
        return f"GR-{self.id}"



class GoodsReceiptItem(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    receipt = models.ForeignKey(GoodsReceipt, on_delete=models.PROTECT, related_name="goods_receipt")
    order_item = models.ForeignKey(PurchaseOrderItem, on_delete=models.PROTECT, related_name="goods_receipt_items")
    quantity_received = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal(0.00))
    unit_cost = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal(0.00))


    def clean(self):
        super().clean()

        if self.receipt_id and self.order_item_id:

            if self.receipt.order_id != self.order_item.order_id:
                raise ValidationError({
                    "order_item":
                        "Item does not belong to this purchase order."
                })

            if self.quantity_received is not None:

                previously_received = (
                    self.order_item.goods_receipt_items
                    .exclude(pk=self.pk)
                    .aggregate(total=Sum("quantity_received"))
                    ["total"] or Decimal("0.000")
                )

                remaining = (
                    self.order_item.quantity_ordered
                    - previously_received
                )

                if self.quantity_received > remaining:
                    raise ValidationError({
                        "quantity_received":
                            f"Only {remaining} remains outstanding."
                    })

    def line_cost(self):
        return (
            self.quantity_received * self.unit_cost
        ).quantize(Decimal("0.01"))

    def __str__(self):
        return str(self.order_item.product)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(quantity_received__gt=0),
                name="receipt_item_positive_quantity"
            ),
            models.CheckConstraint(
                condition=Q(unit_cost__gte=0),
                name="receipt_item_nonnegative_cost"
            ),
            models.UniqueConstraint(
                fields=["receipt_id", "order_item_id"],
                name="unique_order_item_per_receipt"
            )
        ]







                                       


