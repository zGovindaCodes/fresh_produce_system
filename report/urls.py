from django.urls import path

from . import views

app_name = "report"

urlpatterns = [
    path("sales/", views.SalesReportView.as_view(), name="sales"),
    path("inventory/", views.InventoryReportView.as_view(), name="inventory"),
    path("purchase/", views.PurchaseReportView.as_view(), name="purchase"),
    path("spoilage/", views.SpoilageReportView.as_view(), name="spoilage"),
    path("export/", views.ReportExportView.as_view(), name="export"),
]

