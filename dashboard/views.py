
from django.views.generic import TemplateView
from datetime import datetime, time, timedelta
from decimal import Decimal

from django.db.models import Sum
from django.utils import timezone

from inventory.models import InventoryStock, StockMovement
from product.models import Product
from sales.models import Sale
#from django.contrib.auth.decorators import login_required
#from django.core.exceptions import PermissionDenied
#from django.shortcuts import render

#from business.models import BusinessMembership
#from django.http import HttpResponseForbidden
#from business.services import get_active_membership

from authorization.mixins import BusinessPermissionMixin
from authorization.permissions import Permission

#import logging

# https://docs.djangoproject.com/en/6.1/ref/class-based-views/base/#:~:text=TemplateView

class BaseMenuView(BusinessPermissionMixin, TemplateView):
    menu_permissions = {}

    def get_context_data(self, **kwargs):

        context = super().get_context_data(**kwargs)

        permissions = {
            action: self.authorization.can(permission)
            for action, permission in self.menu_permissions.items()
        }
        print("Permissions:", permissions)

        context.update(
            {
            "business": self.membership.business,
            "membership": self.membership,
            "role": self.membership.role,
            "permissions": permissions,
            }
        )

        return context
    
class LandingPageView(TemplateView):

    template_name = "landing/index.html"

    
    
    

class DashboardView(BaseMenuView):

    template_name = "dashboard/index.html"

    menu_permissions = {
        "product_management": Permission.PRODUCT_VIEW,
        "user_management": Permission.USER_VIEW,
        "purchase_management": Permission.PURCHASE_VIEW,
        "inventory_management": Permission.INVENTORY_VIEW,
        "sales_management": Permission.SALES_VIEW,
        "POS": Permission.POS_USE,
        "customer_management": Permission.CUSTOMER_VIEW,
        "reports": Permission.REPORT_SALES,
        "settings":Permission.SETTINGS_VIEW
    }
    def get_template_names(self):
        if self.request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return "dashboard/parts/dashboard_content.html"
        
        return self.template_name

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        business = self.membership.business
        today = timezone.localdate()
        start_today = timezone.make_aware(datetime.combine(today, time.min))
        end_today = timezone.make_aware(datetime.combine(today, time.max))

        can_see_financials = self.authorization.can(
            Permission.REPORT_SALES
        ) or self.authorization.can(Permission.REPORT_FINANCIAL)
        can_see_inventory = self.authorization.can(Permission.INVENTORY_VIEW)
        can_use_pos = self.authorization.can(Permission.POS_USE)

        completed_sales = Sale.objects.filter(
            business=business,
            status=Sale.Status.COMPLETED,
        )
        today_sales = completed_sales.filter(
            created_at__range=(start_today, end_today)
        )

        total_sales = today_sales.aggregate(
            total=Sum("grand_total")
        )["total"]
        transaction_count = today_sales.count()

        product_count = Product.objects.filter(
            business=business,
            is_active=True,
        ).count()

        low_stock_stocks = (
            InventoryStock.objects.filter(
                product__business=business,
                product__is_active=True,
            ).select_related("product")
        )
        low_stock_stocks = [
            stock for stock in low_stock_stocks
            if stock.quantity_on_hand <= stock.product.reorder_level
        ]

        stock_movement_count = StockMovement.objects.filter(
            product__business=business,
            created_at__range=(start_today, end_today),
        ).count()

        recent_sales = completed_sales.select_related(
            "customer",
            "cashier",
        ).order_by("-completed_at", "-created_at")[:5]

        weekly_sales = []
        for offset in range(6, -1, -1):
            date = today - timedelta(days=offset)
            start = timezone.make_aware(datetime.combine(date, time.min))
            end = timezone.make_aware(datetime.combine(date, time.max))
            total = completed_sales.filter(
                created_at__range=(start, end)
            ).aggregate(total=Sum("grand_total"))["total"]
            weekly_sales.append({
                "date": date.strftime("%a"),
                "total": float(total or Decimal("0.00")),
            })

        low_stock_products = [
            {
                "name": stock.product.name,
                "quantity": stock.quantity_on_hand,
                "minimum": stock.product.reorder_level,
            }
            for stock in low_stock_stocks[:8]
        ]

        context.update({
            "today": today,
            "can_see_financials": can_see_financials,
            "can_see_inventory": can_see_inventory,
            "can_use_pos": can_use_pos,
            "total_sales": total_sales,
            "transaction_count": transaction_count,
            "product_count": product_count,
            "low_stock_count": len(low_stock_stocks),
            "stock_movement_count": stock_movement_count,
            "low_stock_products": low_stock_products,
            "recent_sales": [
                {
                    "reference": sale.sale_number,
                    "cashier": sale.cashier.get_full_name() or sale.cashier.username,
                    "total": sale.grand_total,
                    "status": sale.status,
                }
                for sale in recent_sales
            ],
            "weekly_sales": weekly_sales,
            "data_connected": (
                product_count > 0
                or completed_sales.exists()
                or bool(low_stock_stocks)
                or stock_movement_count > 0
            ),
        })
        return context
    

class ProductManagementView(BaseMenuView):

    template_name = "dashboard/product_management_menu.html"

    required_permission = Permission.PRODUCT_VIEW


    menu_permissions = {
        "view": Permission.PRODUCT_VIEW,
        "add": Permission.PRODUCT_ADD,
        "edit": Permission.PRODUCT_EDIT,
        "delete": Permission.PRODUCT_DELETE,
        "adjust_stock": Permission.PRODUCT_ADJUST_STOCK
    }

class UserManagementView(BaseMenuView):

    template_name = "dashboard/user_management_menu.html"

    required_permission = Permission.USER_VIEW

    menu_permissions = {
        "view": Permission.USER_VIEW,
        "add": Permission.USER_ADD,
        "edit": Permission.USER_EDIT,
        "delete": Permission.USER_DELETE,
        "deactivate": Permission.USER_DEACTIVATE
    }


class InventoryManagementView(BaseMenuView):

    template_name = "dashboard/inventory_management_menu.html"

    required_permission = Permission.INVENTORY_VIEW

    menu_permissions = {
        "view": Permission.INVENTORY_VIEW,
        "add": Permission.INVENTORY_ADD,
        "edit": Permission.INVENTORY_EDIT,
    }


class PurchaseManagementView(BaseMenuView):

    template_name = "dashboard/purchase_management_menu.html"

    required_permission = Permission.PURCHASE_VIEW

    menu_permissions = {
        "view": Permission.PURCHASE_VIEW,
        "add": Permission.PURCHASE_ADD,
        "order": Permission.PURCHASE_ORDER,
        "receive": Permission.PURCHASE_RECEIVE,
    }

class CustomerManagementView(BaseMenuView):

    template_name= "dashboard/customer_management_menu.html"

    required_permission = Permission.CUSTOMER_VIEW

    menu_permissions = {
        "view": Permission.CUSTOMER_VIEW,
        "add": Permission.CUSTOMER_ADD,
        "edit": Permission.CUSTOMER_EDIT,
        "delete": Permission.CUSTOMER_DELETE, #deactivate - may cause cascading errors
        "deactivate": Permission.CUSTOMER_DEACTIVATE
    }

class SalesManagementView(BaseMenuView):

    template_name= "dashboard/sales_management_menu.html"

    required_permission = Permission.SALES_VIEW

    menu_permissions = {
        "view": Permission.SALES_VIEW,
        "cancel": Permission.SALES_CANCEL,
        "refund": Permission.SALES_REFUND,
        #"delete": Permission.SALES_DELETE #deactivate - may cause cascading errors
    }

class ReportsView(BaseMenuView):

    template_name = "dashboard/report_menu.html"

    required_permission = Permission.REPORT_SALES

    menu_permissions = {
        "view": Permission.REPORT_SALES,
    }

class PosMenuView(BaseMenuView):

    template_name = "dashboard/pos_menu.html"

    required_permission = Permission.POS_USE

    menu_permissions = {
        "view": Permission.POS_USE,
    }

class SettingsView(BaseMenuView):

    template_name= "dashboard/settings_menu.html"

    required_permission = Permission.SETTINGS_VIEW

    menu_permissions = {
        "view": Permission.SETTINGS_VIEW,
        "edit": Permission.SETTINGS_EDIT
    }







'''
@login_required
def dashboard(request):
    membership = (
        BusinessMembership.objects
        .select_related("business")
        .filter(
            user=request.user,
            is_active=True,
            business__is_active=True,
        )
        .first()
    )

    if membership is None:
        raise PermissionDenied(
            "You do not have access to an active business."
        )

####menu permissions#####

    menu_permissions = {
        "product_management": membership.can("product.view"),
        "user_management": membership.can("users.view"),
        "purchase_management": membership.can("inventory.view"),
        "sales_management": membership.can("sales.view"),
        "POS": membership.can("pos.use"),
        "customer_management": membership.can("customers.view"),
        "reports": membership.can("reports.sales"),
    }

    #product_permissions = membership.can("product.view")
    print("Menu Permissions:", menu_permissions)  # Debugging line

    context = {
        "business": membership.business,
        "membership": membership,
        "role": membership.role,
        "permissions": menu_permissions,
    }

    return render(request, "dashboard/index.html", context)



@login_required
def product_management_menu(request):

    membership = get_active_membership(request)

    if membership is None:
        return HttpResponseForbidden(
            "No active business membership."
        )

    product_management_permissions={
        "view": membership.can("product.view"),
        "add": membership.can("product.add"),
        "edit": membership.can("product.edit"),
        "adjust_stock": membership.can("product.adjust_stock"),
    }


    if not any(product_management_permissions.values()):
        raise PermissionDenied(
            "You do not have permission to view the product management menu."
        )


    print("Product_Management_Permissions:", product_management_permissions)  # Debugging line
    print("Membership Role:", membership.role)  # Debugging line

    return render(
        request,
        "dashboard/product_management_menu.html",
        {
            "business": membership.business,
            "membership": membership,
            "role": membership.role,
            "permissions": product_management_permissions,
            
        }
    )


@login_required
def user_management_menu(request):

    membership = get_active_membership(request)

    if membership is None:
        return HttpResponseForbidden(
            "No active business membership."
        )

    user_management_permissions={
        "view": membership.can("users.view"),
        "add": membership.can("users.add"),
        "edit": membership.can("users.edit"),
        "delete": membership.can("users.delete"),
    }


    if not any(user_management_permissions.values()):
        raise PermissionDenied(
            "You do not have permission to view the user management menu."
        )


    #print("User_Management_Permissions:", user_management_permissions)  # Debugging line
    #print("Membership Role:", membership.role)  # Debugging line
    logging.info("User_Management_Permissions:", user_management_permissions)  #Debugging line
    logging.info("Membership Role:", membership.role)  #Debugging line
    
    return render(
        request,
        "dashboard/user_management_menu.html",
        {
            "business": membership.business,
            "membership": membership,
            "role": membership.role,
            "permissions": user_management_permissions,
            
        }
    )

'''



