from decimal import Decimal

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404

from authorization.permissions import Permission
from authorization.services import check_user_access_permission


from .models import PurchaseOrder


def get_purchase_orders_for_business(membership):

    check_user_access_permission(membership, Permission.PURCHASE_VIEW)

    return (
        PurchaseOrder.objects.filter(
            business=membership.business
        )
        .select_related(
            "supplier",
            "created_by"
        )
        .order_by("-created_at")
    )


def get_purchase_order_for_business(membership,order_id):

    purchase_orders = (get_purchase_orders_for_business(membership))

    return get_object_or_404(purchase_orders, pk=order_id)


def search_purchase_orders(membership, search_query="", status=""):

    purchase_orders = get_purchase_orders_for_business(membership)
    

    search_query = search_query.strip()
    status = status.strip().upper()

    if search_query:

        check_user_access_permission(membership, Permission.PURCHASE_SEARCH)

        purchase_orders = purchase_orders.filter(
            Q(supplier__name__icontains=search_query)
            | Q(status__icontains=search_query)
            | Q(id__icontains=search_query)
        )

    if status:

        purchase_orders = purchase_orders.filter(
            status=status
        )

    return purchase_orders

@transaction.atomic # needs to be atomic. all or nothing is saved
def create_purchase_order(membership, form, formset):

    check_user_access_permission(membership, Permission.PURCHASE_ADD)

    if not form.is_valid() or not formset.is_valid():
        raise ValidationError("Invalid PO info entered")

    order = form.save(commit=False) # don't save parent form yet, set additional system input
    # throws error if these are not sup;lied
    order.business = membership.business
    order.created_by = membership.user
    order.status = order.status.PENDING
    order.full_clean()
    order.save() # save it now then link it to children -> OrderItems

    #iterate every child item form and set attrs
    formset.instance = order
    items = formset.save(commit = False)

    for item in items:
        item.order = order
        item.quantity_received = Decimal("0.00")
        item.full_clean()
        item.save()

    order.total_amount = order.calculate_total()

    #finally update the order total and update time
    order.save(update_fields=["total_amount", "updated_at"])

    return order





    



