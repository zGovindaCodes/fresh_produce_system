
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render

from business.models import BusinessMembership
from django.http import HttpResponseForbidden
from business.services import get_active_membership
import logging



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


    print("User_Management_Permissions:", user_management_permissions)  # Debugging line
    print("Membership Role:", membership.role)  # Debugging line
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


