from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render
from django.shortcuts import redirect
from django.views.decorators.http import require_http_methods

from authorization.services import get_module_permissions
from business.services import get_active_membership
from dashboard.services import get_dashboard_menu_permissions

from .models import Supplier
from .forms import SupplierForm
from .services import (
    add_supplier_to_business,
    deactivate_supplier_for_business,
    get_supplier_for_business,
    get_suppliers_for_business,
    update_supplier_for_business,
)


@login_required
def view_suppliers(request):
    membership = get_active_membership(request)
    if membership is None:
        return render(request, "supplier/view_suppliers.html", {
            "suppliers": Supplier.objects.none(),
            "membership": None,
            "business": None,
            "permissions": {},
        })

    suppliers = get_suppliers_for_business(membership)

    search_query = request.GET.get("q", "").strip()
    if search_query:
        suppliers = suppliers.filter(
            Q(name__icontains=search_query)
            | Q(email__icontains=search_query)
            | Q(phone__icontains=search_query)
        )

    inventory_permissions = get_module_permissions(membership, "INVENTORY")
    inventory_permissions["search"] = inventory_permissions["view"]
    menu_permissions = get_dashboard_menu_permissions(membership)
    context = {
        "suppliers": suppliers,
        "search_query": search_query,
        "membership": membership,
        "business": membership.business,
        "permissions": inventory_permissions | menu_permissions,
    }

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        template = "supplier/parts/view_supplier_content.html"
    else:
        template = "supplier/view_suppliers.html"

    return render(request, template, context)


@login_required
@require_http_methods(["GET", "POST"])
def add_supplier(request):
    membership = get_active_membership(request)
    if membership is None:
        return redirect("accounts:login")

    inventory_permissions = get_module_permissions(membership, "INVENTORY")
    if not inventory_permissions.get("add", False):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied("You are not allowed to add suppliers.")

    menu_permissions = get_dashboard_menu_permissions(membership)

    if request.method == "POST":
        form = SupplierForm(
            request.POST,
            business=membership.business,
        )

        if form.is_valid():
            supplier = add_supplier_to_business(membership, form)
            messages.success(
                request,
                f"{supplier.name} was successfully added.",
            )
            return redirect("supplier:view_suppliers")
    else:
        form = SupplierForm(business=membership.business)

    context = {
        "form": form,
        "membership": membership,
        "business": membership.business,
        "permissions": inventory_permissions | menu_permissions,
    }

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        template = "supplier/parts/add_supplier_content.html"
    else:
        template = "supplier/add_supplier.html"

    return render(request, template, context)


@login_required
@require_http_methods(["GET", "POST"])
def edit_supplier(request, supplier_id):
    membership = get_active_membership(request)
    if membership is None:
        return redirect("accounts:login")

    inventory_permissions = get_module_permissions(membership, "INVENTORY")
    menu_permissions = get_dashboard_menu_permissions(membership)
    supplier = get_supplier_for_business(membership, supplier_id)

    if request.method == "POST":
        form = SupplierForm(
            request.POST,
            instance=supplier,
            business=membership.business,
        )

        if form.is_valid():
            updated_supplier = update_supplier_for_business(
                membership,
                supplier,
                form,
            )
            messages.success(
                request,
                f"{updated_supplier.name} was updated successfully.",
            )
            return redirect("supplier:view_suppliers")
    else:
        form = SupplierForm(
            instance=supplier,
            business=membership.business,
        )

    context = {
        "form": form,
        "supplier": supplier,
        "membership": membership,
        "business": membership.business,
        "permissions": inventory_permissions | menu_permissions,
    }

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        template = "supplier/parts/edit_supplier_content.html"
    else:
        template = "supplier/edit_supplier.html"

    return render(request, template, context)


@login_required
@require_http_methods(["POST"])
def deactivate_supplier(request, supplier_id):
    membership = get_active_membership(request)
    if membership is None:
        return redirect("accounts:login")

    supplier = deactivate_supplier_for_business(membership, supplier_id)
    messages.success(
        request,
        f"{supplier.name} was successfully deactivated.",
    )
    return redirect("supplier:view_suppliers")
