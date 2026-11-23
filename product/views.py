from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from business.models import BusinessMembership
from business.services import get_active_membership
from authorization.permissions import Permission
from authorization.services import get_module_permissions
from .services import get_products_for_business
from .forms import ProductForm
from django.db.models import Q


@login_required
def view_products(request):


    membership = get_active_membership(request)
    
    products = get_products_for_business(membership) #implement in services.py

    user_permissions = get_module_permissions(membership, "PRODUCT")
    
    from dashboard.services import get_dashboard_menu_permissions
        
    menu_permissions = get_dashboard_menu_permissions(membership)
    
    context = {
        "products": products,
        "membership": membership,
        "business": membership.business,
        "permissions": user_permissions | menu_permissions
    }
    #print("userP:", user_permissions)

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        template = "products/parts/view_products_content.html"
    else:
        template = "products/view_products.html"

    return render(request, template, context)


@login_required
def add_products(request):
    error_message = ""
    membership = get_active_membership(request)
    business = membership.business

    if(request.method=="POST"):

        form = ProductForm(request.POST, business=business)

        if(form.is_valid()):
            product = form.save(commit=False)
            product.business = business
            product.save()
            error_message= "Product saved Successfully"
            print("SUCCESS: Product saved:", product.name)
            messages.success(
                    request,
                    f"{product.name} was successfully saved."
                )
            return redirect("product:view_products")

        else:
            error_message= "Error: Could not save product"
            print("FORM VALIDATION ERRORS:", form.errors.as_json())
            messages.error(
                request,
                f"error saving, check {product.name} details and try again"
            )
            return redirect("product:add_products")
    
    products = get_products_for_business(membership)
    user_permissions = get_module_permissions(membership, "PRODUCT")

    from dashboard.services import get_dashboard_menu_permissions
    
    menu_permissions = get_dashboard_menu_permissions(membership)

    from .models import Category, UnitOfMeasure
    categories = Category.objects.filter(pk__in=products.values("category_id"))
    uom = UnitOfMeasure.objects.filter(pk__in=products.values("Unit_Of_Measure_id"))
    
    context = {
        "units": uom,
        "categories":categories,
        "products": products,
        "membership": membership,
        "business": membership.business,
        "permissions": user_permissions | menu_permissions,
        "error_message": error_message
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

        #products = products.filter(name__icontains=search_query)
        products = products.filter(
            Q(name__icontains=search_query) | 
            Q(sku__icontains=search_query)
        )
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

@login_required
@require_POST
def edit_products(request, product_id):

    # Get the user's active business membership.
    membership = get_active_membership(request)
    from .services import delete_product_for_business
    # Call the service function.
    product = delete_product_for_business(membership, product_id)

    messages.success(
        request,
        f"{product.name} was successfully deactivated."
    )

    return redirect("product:view_products")


@login_required
@require_POST
def delete_products(request, product_id):

    # Get the user's active business membership.
    membership = get_active_membership(request)
    from .services import delete_product_for_business
    # Call the service function.
    product = delete_product_for_business(membership, product_id)

    messages.success(
        request,
        f"{product.name} was successfully deactivated."
    )

    return redirect("product:view_products")

