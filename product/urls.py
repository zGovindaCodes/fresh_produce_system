from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = "product"

urlpatterns = [

    path('', views.view_products, name='view_products'),
    path('add', views.add_products, name='add_products'),
    path('search', views.search_products, name='search_products')

]   

