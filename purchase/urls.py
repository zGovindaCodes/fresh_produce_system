from django.urls import path

from . import views

app_name = "purchase"

urlpatterns = [
    path("orders/",views.PurchaseOrderListView.as_view(),name="view_purchase_orders"),
    path("orders/add/",views.PurchaseOrderCreateView.as_view(),name="add_purchase_order"),
    path(
        "orders/<uuid:order_id>/order/",
        views.PurchaseOrderPlaceView.as_view(),
        name="place_purchase_order",
    ),
    path(
        "orders/<uuid:order_id>/receive/",
        views.GoodsReceiptCreateView.as_view(),
        name="receive_goods",
    ),
]
