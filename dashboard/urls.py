from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name= 'dashboard'

urlpatterns = [
    path('', views.LandingPageView.as_view(), name='landing_index'),

    path('dashboard/',views.DashboardView.as_view(), name='dashboard_index'),

    ##product management menu
    path('menu/products', views.ProductManagementView.as_view(), name='product_management_menu'),
    #To add (view product, add product, edit product, delete product, adjust stock )

    #user_management_menu
    path('menu/users', views.UserManagementView.as_view(), name='user_management_menu'),

    path('menu/customers', views.CustomerManagementView.as_view(), name="customer_management_menu"),

    path('menu/purchases', views.PurchaseManagementView.as_view(), name="purchase_management_menu"),

    path('menu/inventory', views.InventoryManagementView.as_view(), name="inventory_management_menu"),

    path('menu/reports', views.ReportsView.as_view(), name="report_menu"),

    path('menu/sales', views.SalesManagementView.as_view(), name='sales_management_menu'),
    
    path('menu/pos', views.PosMenuView.as_view(), name="pos_menu"),

    path('menu/settings', views.SettingsView.as_view(), name="settings_menu")


]