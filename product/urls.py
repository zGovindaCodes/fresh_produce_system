from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = "product"

urlpatterns = [

    path('products/', views.view_products, name='view_products'),
    path('products/add', views.add_products, name='add_products'),
    path('products/search', views.search_products, name='search_products')
]   

