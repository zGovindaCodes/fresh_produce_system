from django.contrib import admin

from .models import InventoryStock, StockMovement


@admin.register(InventoryStock)
class InventoryStockAdmin(admin.ModelAdmin):
    list_display = ("product", "quantity_on_hand", "updated_at")
    search_fields = ("product__name", "product__sku")
    list_select_related = ("product",)


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = (
        "product",
        "movement_type",
        "quantity_change",
        "quantity_after",
        "created_by",
        "created_at",
    )
    list_filter = ("movement_type", "created_at")
    search_fields = ("product__name", "product__sku", "reason")
    list_select_related = ("product", "created_by")
