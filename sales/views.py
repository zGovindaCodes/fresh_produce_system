import json
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import redirect

from customer.services import get_active_customers_for_business
from product.models import Product

from .base_view import SalesBaseView
from .models import Payment
from .services import (
    cancel_sale,
    create_sale,
    get_sale_for_business,
    get_sales_for_business,
    refund_sale,
)


class SaleListView(SalesBaseView):
    def get(self, request):
        self.check_permission("view")
        return self.render_page("sales/sale_list.html", "sales/parts/sale_list_content.html", sales=get_sales_for_business(self.membership))


class SaleSearchView(SalesBaseView):
    def get(self, request):
        self.check_permission("view")
        query = request.GET.get("q", "").strip()
        sales = get_sales_for_business(self.membership)
        if query:
            sales = sales.filter(Q(sale_number__icontains=query) | Q(customer__name__icontains=query) | Q(cashier__username__icontains=query))
        return self.render_page("sales/sale_list.html", "sales/parts/sale_list_content.html", sales=sales, search_query=query)


class POSView(SalesBaseView):
    def get(self, request):
        self.check_permission("create")
        products = Product.objects.filter(business=self.business, is_active=True).select_related("category", "Unit_Of_Measure")
        # Customers come from the customer app (Customer Management).
        # The POS only selects them, or adds one through the shared modal.
        customers = get_active_customers_for_business(self.membership)
        #print("Product images:", [product.image if product.image else None for product in products])
        return self.render_page(
            "sales/pos.html",
            "sales/parts/pos_content.html",
            products=products,
            customers=customers,
        )


    def post(self, request):
        self.check_permission("create")
        try:
            payload = json.loads(request.body or "{}")
            items = payload.get("items", [])
            discount = Decimal(str(payload.get("discount", "0")))
            tax_rate = Decimal(str(payload.get("tax_rate", "0")))
            payments = payload.get("payments") or [{"method": Payment.Method.CASH, "amount": payload.get("amount_paid", "0")}]
            sale = create_sale(self.membership, items, customer_id=payload.get("customer_id") or None, payments=payments, discount=discount, tax_rate=tax_rate, notes=payload.get("notes", ""))
            return JsonResponse({"success": True, "sale_id": str(sale.id), "sale_number": sale.sale_number, "grand_total": str(sale.grand_total), "change_due": str(sale.change_due)})
        except (json.JSONDecodeError, InvalidOperation, ValueError) as exc:
            return JsonResponse({"success": False, "error": str(exc)}, status=400)


class SaleDetailView(SalesBaseView):
    def get(self, request, sale_id):
        self.check_permission("view")
        sale = get_sale_for_business(self.membership, sale_id)
        return self.render_page("sales/sale_detail.html", "sales/parts/sale_detail_content.html", sale=sale)


class SaleCancelView(SalesBaseView):
    def post(self, request, sale_id):
        self.check_permission("cancel")
        try:
            sale = cancel_sale(self.membership, sale_id)
            messages.success(request, f"Sale {sale.sale_number} was cancelled.")
        except ValueError as exc:
            messages.error(request, str(exc))
        return redirect("sales:sale_detail", sale_id=sale_id)


class SaleRefundView(SalesBaseView):
    def post(self, request, sale_id):
        self.check_permission("refund")
        try:
            sale = refund_sale(self.membership, sale_id)
            messages.success(request, f"Sale {sale.sale_number} was refunded.")
        except ValueError as exc:
            messages.error(request, str(exc))
        return redirect("sales:sale_detail", sale_id=sale_id)


class ProductAutocompleteView(SalesBaseView):
    def get(self, request):
        self.check_permission("view")
        query = request.GET.get("q", "").strip()
        if len(query) < 2:
            return JsonResponse({"products": []})
        products = Product.objects.filter(business=self.business, is_active=True).filter(Q(name__icontains=query) | Q(sku__icontains=query))[:10]
        return JsonResponse({"products": [{"id": str(p.id), "name": p.name, "sku": p.sku, "selling_price": str(p.selling_price)} for p in products]})
