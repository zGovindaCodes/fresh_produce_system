from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render

from business.models import BusinessMembership
from business.services import get_active_membership
from authorization.permissions import Permission
from authorization.services import get_module_permissions
from .services import get_products_for_business


@login_required
def view_products(request):


    membership = get_active_membership(request)
    
    products = get_products_for_business(membership) #implement in services.py

    user_permissions = get_module_permissions(membership, "PRODUCT")

    context = {
        "products": products,
        "membership": membership,
        "business": membership.business,
        "permissions": user_permissions
    }
    #print("userP:", user_permissions)

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        template = "products/parts/view_products_content.html"
    else:
        template = "products/view_products.html"

    return render(request, template, context)


@login_required
def add_products(request):


    membership = get_active_membership(request)
    
    products = get_products_for_business(membership) #implement in services.py

    user_permissions = get_module_permissions(membership, "PRODUCT")

    context = {
        "products": products,
        "membership": membership,
        "business": membership.business,
        "permissions": user_permissions
    }
    #print("userP:", user_permissions)

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        template = "products/parts/add_products_content.html"
    else:
        template = "products/add_products.html"

    return render(request, template, context)
    


def search_products(request):

    search_query= request.GET.get("search_products", "").strip()

    membership = get_active_membership(request)
    
    products = get_products_for_business(membership) #implement in services.py

    user_permissions = get_module_permissions(membership, "PRODUCT")

    if(not user_permissions['search']):
        raise PermissionDenied
    
    else:

        products = products.filter(name__icontains=search_query)
        from dashboard.services import get_dashboard_menu_permissions

        menu_permissions = get_dashboard_menu_permissions(membership)
        context = {
            "products": products,
            "membership": membership,
            "business": membership.business,
            "permissions": user_permissions | menu_permissions
            #"menu_permissions": menu_permissions
        }
        print("menu_Perms:", menu_permissions)
        print("searched_returned:", products)

        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            template = "products/parts/view_products_content.html"
        else:
            template = "products/view_products.html"

        return render(request, template, context)




