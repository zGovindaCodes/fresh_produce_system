from django.contrib import admin

from .models import Customer, Payment, Sale, SaleItem


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "business", "is_active")
    list_filter = ("is_active", "business")
    search_fields = ("name", "phone", "email")


class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 0


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ("sale_number", "business", "cashier", "status", "grand_total", "created_at")
    list_filter = ("status", "business", "created_at")
    search_fields = ("sale_number", "cashier__username", "customer__name")
    inlines = [SaleItemInline, PaymentInline]
