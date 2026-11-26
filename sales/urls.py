from django.urls import path

from . import views

app_name = "sales"

urlpatterns = [
    path("", views.SaleListView.as_view(), name="sale_list"),
    path("pos/", views.POSView.as_view(), name="pos"),
    path("<uuid:sale_id>/", views.SaleDetailView.as_view(), name="sale_detail"),
    path("<uuid:sale_id>/cancel/", views.SaleCancelView.as_view(), name="sale_cancel"),
    path("<uuid:sale_id>/refund/", views.SaleRefundView.as_view(), name="sale_refund"),
    path("search/", views.SaleSearchView.as_view(), name="sale_search"),
    path("products/autocomplete/", views.ProductAutocompleteView.as_view(), name="product_autocomplete"),
    path("customers/", views.CustomerListView.as_view(), name="customer_list"),
    path("customers/add/", views.CustomerCreateView.as_view(), name="customer_add"),
    path("customers/<uuid:customer_id>/edit/", views.CustomerUpdateView.as_view(), name="customer_edit"),
    path("customers/<uuid:customer_id>/deactivate/", views.CustomerDeactivateView.as_view(), name="customer_deactivate"),
]
