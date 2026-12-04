from django.urls import path

from . import views

app_name = "customer"

# Mounted at /customer/ in config/urls.py
urlpatterns = [
    path("customers/", views.CustomerListView.as_view(), name="view_customers"),
    path("customers/add/", views.CustomerAddView.as_view(), name="add_customer"),
    path("customers/<uuid:customer_id>/edit/", views.CustomerEditView.as_view(), name="edit_customer"),
    path("customers/<uuid:customer_id>/deactivate/", views.CustomerDeactivateView.as_view(), name="deactivate_customer"),
]
