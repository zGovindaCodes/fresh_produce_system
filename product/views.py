from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.http import JsonResponse

from business.models import BusinessMembership
from business.services import get_active_membership
from authorization.permissions import Permission
from authorization.services import get_module_permissions
from .services import get_products_for_business
from .forms import ProductForm
from django.db.models import Q
from .models import Product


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
def edit_products(request, product_id):

    membership = get_active_membership(request)

    user_permissions = get_module_permissions(
        membership, "PRODUCT"
    )

    # User must be allowed to view product details
    if not user_permissions.get("view", False):
        raise PermissionDenied

    # Only retrieve the product belonging to this business
    product = get_object_or_404(
        Product,
        id=product_id,
        business=membership.business
    )

    can_edit = user_permissions.get("edit", False)

    if request.method == "POST":

        if not can_edit:
            raise PermissionDenied

        form = ProductForm(
            request.POST,
            instance=product
        )

        if form.is_valid():

            updated_product = form.save(commit=False)

            # Preserve the product's business
            updated_product.business = membership.business

            updated_product.save()

            messages.success(
                request,
                f"{updated_product.name} was updated successfully."
            )

            return redirect("product:view_products")

    else:
        form = ProductForm(instance=product)

    from .models import Category, UnitOfMeasure
    categories = Category.objects.all()
    uom = UnitOfMeasure.objects.all()

    from dashboard.services import get_dashboard_menu_permissions
        
    menu_permissions = get_dashboard_menu_permissions(membership)


    context = {
        "form": form,
        "product": product,
        "categories": categories,
        "units": uom,
        "selected_category_id": str(product.category_id),
        "selected_unit_id": str(product.Unit_Of_Measure_id),
        "membership": membership,
        "business": membership.business,
        "permissions": user_permissions | menu_permissions,
        "can_edit": can_edit,
        "is_edit": True,
    }

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        template = "products/parts/edit_products_content.html"
    else:
        template = "products/edit_products.html"

    return render(request, template, context)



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


from django.urls import reverse

@login_required
def search_auto_complete(request):

    membership = get_active_membership(request)

    user_permissions = get_module_permissions(membership, "PRODUCT")

    if not user_permissions["search"]:
        raise PermissionDenied

    search_query = request.GET.get("q", "").strip()

    if len(search_query) < 2:
        return JsonResponse({"products": []})

    products = get_products_for_business(membership)

    products = products.filter(
        Q(name__icontains=search_query) |
        Q(sku__icontains=search_query)
    )[:10]

    suggestions = [
        {
            "id": str(product.id),
            "name": product.name,
            "sku": product.sku,
            "selling_price": product.selling_price,
            "url": reverse(
                "product:edit_products",
                args=[product.id]
            )
        }
        for product in products
    ]

    return JsonResponse({
        "products": suggestions
    })

