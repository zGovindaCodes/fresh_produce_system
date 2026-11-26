import uuid
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone

from authorization.permissions import Permission
from authorization.services import check_user_access_permission
from product.models import Product

from .models import Customer, Payment, Sale, SaleItem


MONEY = Decimal("0.01")
QUANTITY = Decimal("0.0001")


def money(value):
    try:
        return Decimal(str(value)).quantize(MONEY, rounding=ROUND_HALF_UP)
    except (InvalidOperation, TypeError, ValueError):
        return Decimal("0.00")


def get_sales_for_business(membership):
    check_user_access_permission(membership, Permission.SALES_VIEW)
    return Sale.objects.filter(business=membership.business).select_related("cashier", "customer").prefetch_related("items__product", "payments")


def get_sale_for_business(membership, sale_id):
    check_user_access_permission(membership, Permission.SALES_VIEW)
    return get_object_or_404(Sale, id=sale_id, business=membership.business)


def generate_sale_number(business):
    today = timezone.localdate()
    prefix = f"SALE-{today:%Y%m%d}-"
    last = Sale.objects.filter(business=business, sale_number__startswith=prefix).order_by("sale_number").last()
    if last:
        try:
            sequence = int(last.sale_number.rsplit("-", 1)[-1]) + 1
        except (TypeError, ValueError):
            sequence = 1
    else:
        sequence = 1
    candidate = f"{prefix}{sequence:04d}"
    while Sale.objects.filter(business=business, sale_number=candidate).exists():
        sequence += 1
        candidate = f"{prefix}{sequence:04d}"
    return candidate


@transaction.atomic
def create_sale(membership, items, customer_id=None, payments=None, discount=Decimal("0.00"), tax_rate=Decimal("0.00"), notes=""):
    check_user_access_permission(membership, Permission.SALES_CREATE)

    if not items:
        raise ValueError("A sale must contain at least one product.")

    discount_total = money(max(Decimal("0.00"), discount))
    tax_rate = max(Decimal("0.00"), tax_rate)
    customer = None
    if customer_id:
        customer = get_object_or_404(Customer, id=customer_id, business=membership.business, is_active=True)

    sale = Sale.objects.create(
        business=membership.business,
        cashier=membership.user,
        customer=customer,
        sale_number=generate_sale_number(membership.business),
        status=Sale.Status.COMPLETED,
        discount_total=discount_total,
        notes=notes,
    )

    subtotal = Decimal("0.00")
    tax_total = Decimal("0.00")

    for row in items:
        product = get_object_or_404(Product, id=row["product_id"], business=membership.business, is_active=True)
        try:
            quantity = Decimal(str(row.get("quantity", "1")))
        except (InvalidOperation, TypeError):
            raise ValueError("Invalid quantity.")
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")

        quantity = quantity.quantize(QUANTITY, rounding=ROUND_HALF_UP)
        unit_price = money(row.get("unit_price", product.selling_price))
        line_discount = money(row.get("discount", Decimal("0.00")))
        line_subtotal = money(quantity * unit_price)
        taxable = max(Decimal("0.00"), line_subtotal - line_discount)
        line_tax = money(taxable * tax_rate / Decimal("100"))
        line_total = money(taxable + line_tax)

        SaleItem.objects.create(
            sale=sale,
            product=product,
            quantity=quantity,
            unit_price=unit_price,
            discount=line_discount,
            tax=line_tax,
            line_total=line_total,
        )
        subtotal += line_subtotal
        tax_total += line_tax

    subtotal = money(subtotal)
    tax_total = money(tax_total)
    grand_total = money(max(Decimal("0.00"), subtotal - discount_total + tax_total))

    amount_paid = Decimal("0.00")
    for payment_row in (payments or [{"method": Payment.Method.CASH, "amount": grand_total}]):
        amount = money(payment_row.get("amount", Decimal("0.00")))
        if amount < 0:
            raise ValueError("Payment amount cannot be negative.")
        Payment.objects.create(
            sale=sale,
            method=payment_row.get("method", Payment.Method.CASH),
            amount=amount,
            reference=payment_row.get("reference", ""),
        )
        amount_paid += amount

    amount_paid = money(amount_paid)
    if amount_paid < grand_total:
        sale.status = Sale.Status.DRAFT
    change_due = money(max(Decimal("0.00"), amount_paid - grand_total))

    sale.subtotal = subtotal
    sale.discount_total = discount_total
    sale.tax_total = tax_total
    sale.grand_total = grand_total
    sale.amount_paid = amount_paid
    sale.change_due = change_due
    sale.completed_at = timezone.now() if sale.status == Sale.Status.COMPLETED else None
    sale.save()
    return sale


@transaction.atomic
def cancel_sale(membership, sale_id):
    check_user_access_permission(membership, Permission.SALES_CANCEL)
    sale = get_object_or_404(Sale, id=sale_id, business=membership.business)
    if sale.status in (Sale.Status.CANCELLED, Sale.Status.REFUNDED):
        raise ValueError("This sale cannot be cancelled.")
    sale.status = Sale.Status.CANCELLED
    sale.completed_at = None
    sale.save(update_fields=["status", "completed_at", "updated_at"])
    return sale


@transaction.atomic
def refund_sale(membership, sale_id):
    check_user_access_permission(membership, Permission.SALES_REFUND)
    sale = get_object_or_404(Sale, id=sale_id, business=membership.business)
    if sale.status != Sale.Status.COMPLETED:
        raise ValueError("Only completed sales can be refunded.")
    sale.status = Sale.Status.REFUNDED
    sale.save(update_fields=["status", "updated_at"])
    return sale


def get_customers_for_business(membership):
    check_user_access_permission(membership, Permission.CUSTOMER_VIEW)
    return Customer.objects.filter(business=membership.business).order_by("name")


def get_customer_for_business(membership, customer_id):
    check_user_access_permission(membership, Permission.CUSTOMER_VIEW)
    return get_object_or_404(Customer, id=customer_id, business=membership.business)


def create_customer(membership, form):
    check_user_access_permission(membership, Permission.CUSTOMER_ADD)
    if not form.is_valid():
        raise ValueError("Invalid customer form.")
    customer = form.save(commit=False)
    customer.business = membership.business
    customer.save()
    return customer


def update_customer(membership, customer, form):
    check_user_access_permission(membership, Permission.CUSTOMER_EDIT)
    if not form.is_valid():
        raise ValueError("Invalid customer form.")
    updated = form.save(commit=False)
    updated.business = membership.business
    updated.save()
    return updated


def deactivate_customer(membership, customer_id):
    check_user_access_permission(membership, Permission.CUSTOMER_DEACTIVATE)
    customer = get_object_or_404(Customer, id=customer_id, business=membership.business)
    customer.deactivate()
    return customer
