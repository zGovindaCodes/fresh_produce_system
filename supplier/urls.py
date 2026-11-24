from django.urls import path

from . import views

app_name = "supplier"

urlpatterns = [
    path("suppliers/", views.view_suppliers, name="view_suppliers"),
    path("suppliers/add/", views.add_supplier, name="add_supplier"),
    path(
        "suppliers/<uuid:supplier_id>/edit/",
        views.edit_supplier,
        name="edit_supplier",
    ),
    path(
        "suppliers/<uuid:supplier_id>/deactivate/",
        views.deactivate_supplier,
        name="deactivate_supplier",
    ),
]
