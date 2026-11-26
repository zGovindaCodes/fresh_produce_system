from django.urls import path

from . import views

app_name = "purchase"

urlpatterns = [
    path("orders/",views.PurchaseOrderListView.as_view(),name="view_purchase_orders"),
    path("orders/add/",views.PurchaseOrderCreateView.as_view(),name="add_purchase_order"),
]
