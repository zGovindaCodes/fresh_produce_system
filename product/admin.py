
# Register your models here.

from django.contrib import admin
from .models import Category, UnitOfMeasure, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "business",
        "is_active",
    )

    list_filter = (
        "business",
        "is_active",
    )

    search_fields = ("name",)


@admin.register(UnitOfMeasure)
class UnitOfMeasureAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "name",
        "dimension",
        "precision",
    )

    search_fields = (
        "code",
        "name",
    )


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "sku",
        "business",
        "category",
        "Unit_Of_Measure",
        "selling_price",
        "reorder_level",
        "is_active",
        "image",
    )

    list_filter = (
        "business",
        "category",
        "is_active",
    )

    search_fields = (
        "name",
        "sku",
    )

    list_per_page = 25
