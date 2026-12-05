from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import DecimalField, F, Q, Value
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404

from authorization.permissions import Permission
from authorization.services import check_user_access_permission
from product.models import Product

from .models import InventoryStock, StockMovement


def get_stock_levels_for_business(membership, search_query="", low_stock=False):
    check_user_access_permission(membership, Permission.INVENTORY_VIEW)

    products = (
        Product.objects.filter(business=membership.business)
        .select_related("category", "Unit_Of_Measure", "inventory_stock")
        .annotate(
            stock_on_hand=Coalesce(
                "inventory_stock__quantity_on_hand",
                Value(Decimal("0.0000")),
                output_field=DecimalField(max_digits=14, decimal_places=4),
            )
        )
        .order_by("name")
    )

    search_query = search_query.strip()
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query)
            | Q(sku__icontains=search_query)
            | Q(category__name__icontains=search_query)
        )

    if low_stock:
        products = products.filter(stock_on_hand__lte=F("reorder_level"))

    return products


def get_stock_movements_for_business(membership):
    check_user_access_permission(membership, Permission.INVENTORY_VIEW)
    return (
        StockMovement.objects.filter(product__business=membership.business)
        .select_related("product", "created_by")
        .order_by("-created_at")
    )


@transaction.atomic
def adjust_stock(membership, product_id, movement_type, quantity, reason):
    check_user_access_permission(membership, Permission.INVENTORY_EDIT)

    product = get_object_or_404(
        Product.objects.select_related("Unit_Of_Measure"),
        pk=product_id,
        business=membership.business,
        is_active=True,
    )

    try:
        movement_type = StockMovement.MovementType(movement_type)
    except ValueError as error:
        raise ValidationError("Select a valid stock adjustment type.") from error

    if movement_type == StockMovement.MovementType.RECEIPT:
        raise ValidationError("Goods receipts must use the receiving workflow.")

    quantity = Decimal(quantity)
    if quantity <= 0:
        raise ValidationError("Adjustment quantity must be greater than zero.")

    if quantity % product.Unit_Of_Measure.precision != Decimal("0"):
        raise ValidationError(
            f"Quantity must be in increments of {product.Unit_Of_Measure.precision}."
        )

    decrease_types = {
        StockMovement.MovementType.SPOILAGE,
        StockMovement.MovementType.DAMAGED,
        StockMovement.MovementType.MISSING,
        StockMovement.MovementType.CORRECTION_OUT,
    }
    quantity_change = -quantity if movement_type in decrease_types else quantity

    stock, _ = InventoryStock.objects.select_for_update().get_or_create(
        product=product,
        defaults={"quantity_on_hand": Decimal("0.0000")},
    )
    new_balance = stock.quantity_on_hand + quantity_change
    if new_balance < 0:
        raise ValidationError(
            f"Insufficient stock. Only {stock.quantity_on_hand} is available."
        )

    stock.quantity_on_hand = new_balance
    stock.save(update_fields=["quantity_on_hand", "updated_at"])

    movement = StockMovement(
        product=product,
        movement_type=movement_type,
        quantity_change=quantity_change,
        quantity_after=new_balance,
        reason=reason.strip(),
        created_by=membership.user,
    )
    movement.full_clean()
    movement.save()
    return movement
