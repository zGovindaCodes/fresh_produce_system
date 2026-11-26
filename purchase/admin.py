from django.contrib import admin

from .models import (
    GoodsReceipt,
    GoodsReceiptItem,
    PurchaseOrder,
    PurchaseOrderItem,
)


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "business_id",
        "supplier_id",
        "status",
        "total_amount",
        "created_by",
        "created_at",
    )
    list_filter = ("status", "business_id")
    search_fields = (
        "id",
        "supplier_id__name",
        "created_by__username",
    )
    readonly_fields = ("created_at", "updated_at")


@admin.register(PurchaseOrderItem)
class PurchaseOrderItemAdmin(admin.ModelAdmin):
    list_display = (
        "order_id",
        "product_id",
        "quantity_ordered",
        "quantity_received",
        "unit_cost",
    )
    list_filter = ("order_id__status",)
    search_fields = (
        "order_id__id",
        "product_id__name",
        "product_id__sku",
    )


@admin.register(GoodsReceipt)
class GoodsReceiptAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "order_id",
        "received_by_id",
        "received_at",
    )
    list_filter = ("received_at",)
    search_fields = (
        "id",
        "order_id__id",
        "received_by_id__username",
    )
    readonly_fields = ("received_at",)


@admin.register(GoodsReceiptItem)
class GoodsReceiptItemAdmin(admin.ModelAdmin):
    list_display = (
        "receipt_id",
        "order_item_id",
        "quantity_received",
        "unit_cost",
    )
    search_fields = (
        "receipt_id__id",
        "order_item_id__product_id__name",
    )
