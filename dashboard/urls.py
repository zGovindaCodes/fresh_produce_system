from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name= 'dashboard'

urlpatterns = [

    path('',views.dashboard, name='index'),

    ##product management menu
    path('menu/products', views.product_management_menu, name='product_management_menu'),
    #To add (view product, add product, edit product, delete product, adjust stock )

    #user_management_menu
    path('menu/users', views.user_management_menu, name='user_management_menu')

]