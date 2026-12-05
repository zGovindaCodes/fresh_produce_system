from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from business.models import Business, BusinessMembership
from inventory.models import InventoryStock, StockMovement
from product.models import Category, Product, UnitOfMeasure
from supplier.models import Supplier

from .models import (
    GoodsReceipt,
    PurchaseOrder,
    PurchaseOrderItem,
)


class GoodsReceiptFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="inventory-owner",
            email="inventory-owner@example.com",
            password="test-password",
        )
        self.business = Business.objects.create(name="Produce Shop")
        BusinessMembership.objects.create(
            user=self.user,
            business=self.business,
            role=BusinessMembership.role.OWNER,
        )
        self.client.force_login(self.user)

        self.supplier = Supplier.objects.create(
            business=self.business,
            name="Local Supplier",
        )
        self.category = Category.objects.create(
            business=self.business,
            name="Fruit",
        )
        self.unit = UnitOfMeasure.objects.create(
            code="EA",
            name="Each",
            dimension="count",
            precision=Decimal("0.0100"),
        )
        self.product = Product.objects.create(
            name="Apples",
            sku="APPLES",
            business=self.business,
            category=self.category,
            Unit_Of_Measure=self.unit,
            selling_price=Decimal("2.00"),
            cost_price=Decimal("1.00"),
            reorder_level=Decimal("2.00"),
        )
        self.order = PurchaseOrder.objects.create(
            business=self.business,
            supplier=self.supplier,
            created_by=self.user,
            status=PurchaseOrder.Status.ORDERED,
        )
        self.order_item = PurchaseOrderItem.objects.create(
            order=self.order,
            product=self.product,
            quantity_ordered=Decimal("10.00"),
            unit_cost=Decimal("1.00"),
        )
        self.receive_url = reverse(
            "purchase:receive_goods",
            kwargs={"order_id": self.order.pk},
        )

    def post_receipt(self, quantity, unit_cost="1.25"):
        return self.client.post(
            self.receive_url,
            {
                "note": "Delivery checked",
                "items-TOTAL_FORMS": "1",
                "items-INITIAL_FORMS": "1",
                "items-MIN_NUM_FORMS": "0",
                "items-MAX_NUM_FORMS": "1000",
                "items-0-order_item_id": str(self.order_item.pk),
                "items-0-quantity_received": str(quantity),
                "items-0-unit_cost": unit_cost,
            },
        )

    def test_partial_and_final_receipts_update_stock_and_status(self):
        response = self.post_receipt("4.00")

        self.assertRedirects(response, reverse("purchase:view_purchase_orders"))
        self.order.refresh_from_db()
        self.order_item.refresh_from_db()
        stock = InventoryStock.objects.get(product=self.product)
        self.assertEqual(self.order.status, PurchaseOrder.Status.PARTIAL)
        self.assertEqual(self.order_item.quantity_received, Decimal("4.00"))
        self.assertEqual(stock.quantity_on_hand, Decimal("4.0000"))
        self.assertEqual(
            StockMovement.objects.filter(product=self.product).count(),
            1,
        )

        response = self.post_receipt("6.00")

        self.assertRedirects(response, reverse("purchase:view_purchase_orders"))
        self.order.refresh_from_db()
        self.order_item.refresh_from_db()
        stock.refresh_from_db()
        self.assertEqual(self.order.status, PurchaseOrder.Status.RECEIVED)
        self.assertEqual(self.order_item.quantity_received, Decimal("10.00"))
        self.assertEqual(stock.quantity_on_hand, Decimal("10.0000"))
        self.assertEqual(GoodsReceipt.objects.filter(order=self.order).count(), 2)
        self.assertEqual(
            StockMovement.objects.filter(product=self.product).count(),
            2,
        )

    def test_over_receipt_is_rejected_without_changing_stock(self):
        response = self.post_receipt("11.00")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(GoodsReceipt.objects.filter(order=self.order).count(), 0)
        self.assertFalse(InventoryStock.objects.filter(product=self.product).exists())
        self.assertFalse(
            StockMovement.objects.filter(product=self.product).exists()
        )
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, PurchaseOrder.Status.ORDERED)
