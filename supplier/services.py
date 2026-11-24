from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404

from authorization.permissions import Permission
from authorization.services import check_user_access_permission

from .models import Supplier


def get_suppliers_for_business(membership):
    if not check_user_access_permission(membership, Permission.INVENTORY_VIEW):
        raise PermissionDenied("You are not allowed to view suppliers.")

    return (
        Supplier.objects.filter(business=membership.business)
        .select_related("business")
        .order_by("name")
    )


def add_supplier_to_business(membership, form):
    if not check_user_access_permission(membership, Permission.INVENTORY_ADD):
        raise PermissionDenied("You are not allowed to add suppliers.")

    if not form.is_valid():
        raise ValueError("Invalid supplier form.")

    supplier = form.save(commit=False)
    supplier.business = membership.business
    supplier.save()
    return supplier


def get_supplier_for_business(membership, supplier_id):
    if not check_user_access_permission(membership, Permission.INVENTORY_VIEW):
        raise PermissionDenied("You are not allowed to view suppliers.")

    return get_object_or_404(
        Supplier,
        id=supplier_id,
        business=membership.business,
    )


def update_supplier_for_business(membership, supplier, form):
    if not check_user_access_permission(membership, Permission.INVENTORY_EDIT):
        raise PermissionDenied("You are not allowed to modify suppliers.")

    if supplier.business_id != membership.business_id:
        raise PermissionDenied("You cannot modify this supplier.")

    if not form.is_valid():
        raise ValueError("Invalid supplier form.")

    updated_supplier = form.save(commit=False)
    updated_supplier.business = membership.business
    updated_supplier.save()
    return updated_supplier


def deactivate_supplier_for_business(membership, supplier_id):
    if not check_user_access_permission(membership, Permission.INVENTORY_EDIT):
        raise PermissionDenied("You are not allowed to deactivate suppliers.")

    supplier = get_object_or_404(
        Supplier,
        id=supplier_id,
        business=membership.business,
        is_active=True,
    )
    supplier.deactivate()
    return supplier
