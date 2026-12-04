import json
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import redirect

from authorization.permissions import Permission
from authorization.services import check_user_access_permission
from product.models import Product

from .base_view import SalesBaseView
from .forms import CustomerForm
from .models import Payment
from .services import (
    cancel_sale,
    create_customer,
    create_sale,
    deactivate_customer,
    get_customer_for_business,
    get_customers_for_business,
    get_sale_for_business,
    get_sales_for_business,
    refund_sale,
    update_customer,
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
        customers = get_customers_for_business(self.membership).filter(is_active=True)
        return self.render_page(
            "sales/pos.html",
            "sales/parts/pos_content.html",
            products=products,
            customers=customers,
            form=CustomerForm(business=self.business),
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


class CustomerListView(SalesBaseView):
    def get(self, request):
        check_user_access_permission(self.membership, Permission.CUSTOMER_VIEW)
        customers = get_customers_for_business(self.membership)
        query = request.GET.get("q", "").strip()
        if query:
            customers = customers.filter(Q(name__icontains=query) | Q(phone__icontains=query) | Q(email__icontains=query))
        return self.render_page("sales/customer_list.html", "sales/parts/customer_list_content.html", customers=customers, search_query=query)


class CustomerCreateView(SalesBaseView):
    def get(self, request):
        check_user_access_permission(self.membership, Permission.CUSTOMER_VIEW)
        return self.render_form(CustomerForm(business=self.business))

    def post(self, request):
        check_user_access_permission(self.membership, Permission.CUSTOMER_ADD)
        form = CustomerForm(request.POST, business=self.business)
        if form.is_valid():
            customer = create_customer(self.membership, form)
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return JsonResponse(
                    {
                        "success": True,
                        "id": str(customer.id),
                        "name": customer.name,
                    },
                    status=201,
                )
            messages.success(request, f"Customer {customer.name} was created.")
            return redirect("sales:customer_list")
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            error_message = " ".join(
                f"{field}: {error}"
                for field, errors in form.errors.items()
                for error in errors
            )
            return JsonResponse(
                {"success": False, "error": error_message},
                status=400,
            )
        return self.render_form(form)

    def render_form(self, form):
        return self.render_page("sales/customer_form.html", "sales/parts/customer_form_content.html", form=form)


class CustomerUpdateView(SalesBaseView):
    def get_object(self, customer_id):
        return get_customer_for_business(self.membership, customer_id)

    def get(self, request, customer_id):
        check_user_access_permission(self.membership, Permission.CUSTOMER_EDIT)
        customer = self.get_object(customer_id)
        return self.render_form(CustomerForm(instance=customer, business=self.business), customer)

    def post(self, request, customer_id):
        check_user_access_permission(self.membership, Permission.CUSTOMER_EDIT)
        customer = self.get_object(customer_id)
        form = CustomerForm(request.POST, instance=customer, business=self.business)
        if form.is_valid():
            updated = update_customer(self.membership, customer, form)
            messages.success(request, f"Customer {updated.name} was updated.")
            return redirect("sales:customer_list")
        return self.render_form(form, customer)

    def render_form(self, form, customer):
        return self.render_page("sales/customer_form.html", "sales/parts/customer_form_content.html", form=form, customer=customer)


class CustomerDeactivateView(SalesBaseView):
    def post(self, request, customer_id):
        check_user_access_permission(self.membership, Permission.CUSTOMER_DEACTIVATE)
        customer = deactivate_customer(self.membership, customer_id)
        messages.success(request, f"Customer {customer.name} was deactivated.")
        return redirect("sales:customer_list")

