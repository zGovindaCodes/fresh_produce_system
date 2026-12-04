from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import redirect

from .base_view import CustomerBaseView
from .forms import CustomerForm
from .services import (
    create_customer,
    deactivate_customer,
    get_customer_for_business,
    get_customers_for_business,
    update_customer,
)


# ---------------------------------------------------------------------------
# View Customers  (Customer Management > View Customers)
# ---------------------------------------------------------------------------
class CustomerListView(CustomerBaseView):

    def get(self, request):

        self.check_permission("view")

        customers = get_customers_for_business(self.membership)

        # Optional search by name, phone or email
        search_query = request.GET.get("q", "").strip()

        if search_query:
            customers = customers.filter(
                Q(name__icontains=search_query)
                | Q(phone__icontains=search_query)
                | Q(email__icontains=search_query)
            )

        return self.render_page(
            "customer/view_customers.html",
            "customer/parts/view_customers_content.html",
            customers=customers,
            search_query=search_query,
        )


# ---------------------------------------------------------------------------
# Add Customer
#
# Used in two ways:
#   1. Normal page (Customer Management > Add Customer)
#      -> on success, redirect to the customer list
#   2. Add Customer modal (customer list page and POS), sent with fetch()
#      -> returns JSON so the POS can select the new customer right away
#         (handled in static/js/product_modal.js)
# ---------------------------------------------------------------------------
class CustomerAddView(CustomerBaseView):

    def render_form(self, form):
        return self.render_page(
            "customer/customer_form.html",
            "customer/parts/customer_form_content.html",
            form=form,
        )

    def get(self, request):

        self.check_permission("add")

        return self.render_form(CustomerForm(business=self.business))

    def post(self, request):

        self.check_permission("add")

        form = CustomerForm(request.POST, business=self.business)

        # --- Success ---
        if form.is_valid():

            customer = create_customer(self.membership, form)

            # Modal: send back the new customer so the dropdown can select it
            if self.is_ajax():
                return JsonResponse(
                    {"success": True, "id": str(customer.id), "name": customer.name},
                    status=201,
                )

            messages.success(request, f"Customer {customer.name} was created.")
            return redirect("customer:view_customers")

        # --- Validation errors ---
        if self.is_ajax():

            # Join all errors into one message for the modal error box
            error_message = " ".join(
                f"{field}: {error}"
                for field, errors in form.errors.items()
                for error in errors
            )

            return JsonResponse({"success": False, "error": error_message}, status=400)

        # Normal page: show the form again with errors
        return self.render_form(form)


# ---------------------------------------------------------------------------
# Edit Customer
# ---------------------------------------------------------------------------
class CustomerEditView(CustomerBaseView):

    def render_form(self, form, customer):
        return self.render_page(
            "customer/customer_form.html",
            "customer/parts/customer_form_content.html",
            form=form,
            customer=customer,
        )

    def get(self, request, customer_id):

        self.check_permission("edit")

        customer = get_customer_for_business(self.membership, customer_id)
        form = CustomerForm(instance=customer, business=self.business)

        return self.render_form(form, customer)

    def post(self, request, customer_id):

        self.check_permission("edit")

        customer = get_customer_for_business(self.membership, customer_id)
        form = CustomerForm(request.POST, instance=customer, business=self.business)

        if form.is_valid():

            customer = update_customer(self.membership, form)

            messages.success(request, f"Customer {customer.name} was updated.")
            return redirect("customer:view_customers")

        # Show the form again with errors
        return self.render_form(form, customer)


# ---------------------------------------------------------------------------
# Deactivate Customer
# (customers are not deleted because old sales still reference them)
# ---------------------------------------------------------------------------
class CustomerDeactivateView(CustomerBaseView):

    def post(self, request, customer_id):

        self.check_permission("deactivate")

        customer = deactivate_customer(self.membership, customer_id)

        messages.success(request, f"Customer {customer.name} was deactivated.")
        return redirect("customer:view_customers")
