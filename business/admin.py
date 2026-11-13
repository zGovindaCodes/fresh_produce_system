from django.contrib import admin
from business.models import Business, BusinessMembership


# Register your models here.

class BusinessMembershipInline(admin.TabularInline):
    model = BusinessMembership
    extra = 1
    autocomplete_fields = ['user']

@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    list_display = ['name', 'currency_code', 'is_active', 'created_at', 'updated_at']
    list_filter = ['is_active']
    search_fields = ['name']
    inlines = [BusinessMembershipInline]

@admin.register(BusinessMembership)
class BusinessMembershipAdmin(admin.ModelAdmin):
    list_display = ['user', 'business', 'role', 'is_active']
    list_filter = ['role', 'is_active']
    search_fields = ['user__username', 'business__name']

