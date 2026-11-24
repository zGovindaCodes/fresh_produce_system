from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = "product"

urlpatterns = [

    path('products/', views.ProductListView.as_view(), name='view_products'),
    path('products/add', views.ProductAddView.as_view(), name='add_products'),
    path('products/search', views.ProductSearchView.as_view, name='search_products'),
    path('products/<uuid:product_id>/delete', views.ProductDeleteView.as_view(), name='delete_products'),
    path('products/<uuid:product_id>/edit', views.ProductEditView.as_view(), name='edit_products'),
    path('products/autoCompleteSearch', views.ProductAutocompleteView.as_view(), name='search_auto_complete'),
    path('products/uom/adduom', views.UnitOfMeasureCreateView.as_view(), name='add_uom'),
    path('products/uom', views.UnitOfMeasureListView.as_view(), name='view_uom'),
    path('products/uom/<uuid:uom_id>/edit', views.UnitOfMeasureEditView.as_view(), name='edit_uom'),
    path('products/uom/<uuid:uom_id>/delete', views.UnitOfMeasureDeleteView.as_view(), name='delete_uom'),
    path('products/categories', views.CategoryListView.as_view(), name='view_categories'),
    path('products/categories/addcategory', views.CategoryAddView.as_view(), name='add_category'),
    path('products/categories/<uuid:category_id>/edit',views.CategoryEditView.as_view(), name='edit_category'),
    path('products/categories/<uuid:category_id>/delete', views.CategoryDeleteView.as_view(), name='delete_category')

]   

