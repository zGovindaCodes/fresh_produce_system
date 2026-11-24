from django.contrib import admin
from .models import Supplier


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ("name", "business", "phone", "email", "is_active")
    list_filter = ("is_active", "business")
    search_fields = ("name", "phone", "email")
