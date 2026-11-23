from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = "product"

urlpatterns = [

    path('products/', views.view_products, name='view_products'),
    path('products/add', views.add_products, name='add_products'),
    path('products/search', views.search_products, name='search_products'),
    path('products/<uuid:product_id>/delete', views.delete_products, name='delete_products'),
    path('products/<uuid:product_id>/edit', views.edit_products, name='edit_products'),
    path('products/autoCompleteSearch', views.search_auto_complete, name='search_auto_complete')
]   

