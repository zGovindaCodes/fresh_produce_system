"""
Customer business logic.

Views call these functions instead of touching the database directly.
Each function checks the user's permission first.
Other apps (e.g. sales / POS) should also use these functions.
"""

from django.shortcuts import get_object_or_404

from authorization.permissions import Permission
from authorization.services import check_user_access_permission

from .models import Customer


def get_customers_for_business(membership):
    """All customers (active and inactive) for the user's business."""

    check_user_access_permission(membership, Permission.CUSTOMER_VIEW)

    return Customer.objects.filter(business=membership.business).order_by("name")


def get_active_customers_for_business(membership):
    """Only active customers. Used by the POS customer dropdown."""

    return get_customers_for_business(membership).filter(is_active=True)


def get_customer_for_business(membership, customer_id):
    """One customer, only if it belongs to the user's business."""

    check_user_access_permission(membership, Permission.CUSTOMER_VIEW)

    return get_object_or_404(Customer, id=customer_id, business=membership.business)


def create_customer(membership, form):
    """Save a new customer from a valid CustomerForm."""

    check_user_access_permission(membership, Permission.CUSTOMER_ADD)

    if not form.is_valid():
        raise ValueError("Invalid customer form.")

    customer = form.save(commit=False)

    # Always attach the customer to the user's own business
    customer.business = membership.business
    customer.save()

    return customer


def update_customer(membership, form):
    """Save changes to an existing customer from a valid CustomerForm."""

    check_user_access_permission(membership, Permission.CUSTOMER_EDIT)

    if not form.is_valid():
        raise ValueError("Invalid customer form.")

    customer = form.save(commit=False)
    customer.business = membership.business
    customer.save()

    return customer


def deactivate_customer(membership, customer_id):
    """Mark a customer inactive. Customers are never deleted (old sales use them)."""

    check_user_access_permission(membership, Permission.CUSTOMER_DEACTIVATE)

    customer = get_object_or_404(Customer, id=customer_id, business=membership.business)
    customer.deactivate()

    return customer
