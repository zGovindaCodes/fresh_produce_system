from django.urls import path

from .views import (
    InventoryStockListView,
    StockAdjustmentView,
    StockMovementListView,
)

app_name = "inventory"

urlpatterns = [
    path("stock/", InventoryStockListView.as_view(), name="stock_list"),
    path("stock/adjust/", StockAdjustmentView.as_view(), name="stock_adjust"),
    path("movements/", StockMovementListView.as_view(), name="movement_list"),
]
