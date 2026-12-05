
from django.views.generic import TemplateView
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
        "purchase_management": Permission.INVENTORY_VIEW,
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

    template_name = "dashboard/purchase_management_menu.html"

    required_permission = Permission.INVENTORY_VIEW

    menu_permissions = {
        "view": Permission.INVENTORY_VIEW,
        "add": Permission.INVENTORY_ADD,
        "edit": Permission.INVENTORY_EDIT,
    }


class PurchaseManagementView(BaseMenuView):

    template_name = "dashboard/purchase_management_menu.html"

    required_permission = Permission.INVENTORY_VIEW

    menu_permissions = {
        "view": Permission.INVENTORY_VIEW,
        "add": Permission.INVENTORY_ADD,
        "edit": Permission.INVENTORY_EDIT,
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



