from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from authorization.permissions import Permission
from authorization.services import (
    check_user_access_permission,
    get_module_permissions,
)

from business.services import get_active_membership
from dashboard.services import get_dashboard_menu_permissions

from .models import PurchaseOrder
from .services import (
    create_purchase_order,
    mark_purchase_order_ordered,
    receive_purchase_order,
    search_purchase_orders,
)
from .forms import (
    GoodsReceiptForm,
    GoodsReceiptLineFormSet,
    PurchaseOrderForm,
    PurchaseOrderItemFormSet,
)



class PurchaseOrderBaseView(LoginRequiredMixin, View):

    required_permission = None

    def dispatch(self, request, *args, **kwargs):

        if not request.user.is_authenticated:
            return self.handle_no_permission()

        self.membership = get_active_membership(request)

        # if self.membership is None:
        #     raise PermissionDenied("No active business membership.")

        # if self.required_permission is None:
        #     raise PermissionDenied("Unauth, check permissions")

        # if not self.membership.can(self.required_permission):
        #     raise PermissionDenied("Unauth, check permissions")
        check_user_access_permission(self.membership, self.required_permission)

        self.business = self.membership.business

        self.user_permissions = get_module_permissions(self.membership, "PURCHASE")

        return super().dispatch(request, *args, **kwargs)


    def get_context(self, **kwargs):

        menu_permissions = get_dashboard_menu_permissions(
            self.membership
        )

        context = {
            "membership": self.membership,
            "business": self.business,
            "permissions": (
                self.user_permissions | menu_permissions
            )
        }

        context.update(kwargs)

        return context

    def render_page(self, request, context, full_template, partial_template):

        if request.headers.get(
            "X-Requested-With"
        ) == "XMLHttpRequest":

            template = partial_template

        else:

            template = full_template

        return render(request, template, context)


class PurchaseOrderListView(PurchaseOrderBaseView):
    required_permission = Permission.PURCHASE_VIEW

    def get(self, request):
        search_query = request.GET.get("q", "").strip()
        status = request.GET.get("status", "").strip()
        purchase_orders = search_purchase_orders(
            membership=self.membership,
            search_query=search_query,
            status=status,
        )
        
        context = self.get_context(
            purchase_orders = purchase_orders,
            search_query = search_query,
            status = status,
            status_choices = PurchaseOrder.Status.choices
        )

        return self.render_page(
            request=request,
            context = context,
            full_template= "purchase/view_purchase_orders.html",
            partial_template= "purchase/parts/view_purchase_orders_content.html"
        )

class PurchaseOrderCreateView(PurchaseOrderBaseView):
    required_permission = Permission.PURCHASE_ADD

    def get(self, request):

        order = PurchaseOrder(business=self.business, created_by=request.user)

        form = PurchaseOrderForm(instance=order, business=self.business)

        formset = PurchaseOrderItemFormSet(
            instance = order,
            form_kwargs = {
                "business":self.business
            }
            )

        context = self.get_context(form=form, formset=formset)

        return self.render_page(
            request=request,
            context=context,
            full_template="purchase/add_purchase_order.html",
            partial_template="purchase/parts/add_purchase_order_content.html"
        )


    def post(self, request):

        order = PurchaseOrder(business=self.business, created_by=request.user)

        form = PurchaseOrderForm(request.POST, instance=order, business=self.business)

        formset = PurchaseOrderItemFormSet(
            request.POST,
            instance=order,
            form_kwargs={
                "business": self.business
            }
        )

        #if (form.is_valid() and formset.is_valid()): #doesnt validate formset to display errors
        form_valid = form.is_valid() #validate order
        formset_valid = formset.is_valid() #validate order items
        
        if form_valid and formset_valid:
            try:
                create_purchase_order(
                    membership=self.membership,
                    form=form,
                    formset=formset,
                )
            except ValidationError as error:
                form.add_error(None, " ".join(error.messages))
            else:
                messages.success(request, "Purchase order created successfully.")
                return redirect("purchase:view_purchase_orders")

        context = self.get_context(form=form, formset=formset)
        
        return self.render_page(
            request=request,
            context=context,
            full_template="purchase/add_purchase_order.html",
            partial_template="purchase/parts/add_purchase_order_content.html"

        )

class PurchaseOrderPlaceView(PurchaseOrderBaseView):
    required_permission = Permission.PURCHASE_ORDER

    def post(self, request, order_id):
        try:
            order = mark_purchase_order_ordered(self.membership, order_id)
        except ValidationError as error:
            messages.error(request, " ".join(error.messages))
        else:
            messages.success(request, f"PO-{order.pk} is now marked as ordered.")
        return redirect("purchase:view_purchase_orders")


class GoodsReceiptCreateView(PurchaseOrderBaseView):
    required_permission = Permission.PURCHASE_RECEIVE

    def get_order(self, order_id):
        return get_object_or_404(
            PurchaseOrder.objects.filter(business=self.business)
            .select_related("supplier")
            .prefetch_related("items__product__Unit_Of_Measure"),
            pk=order_id,
        )

    def get_initial_items(self, order):
        initial = []
        for item in order.items.all():
            initial.append(
                {
                    "order_item_id": item.pk,
                    "product_name": item.product.name,
                    "quantity_ordered": item.quantity_ordered,
                    "quantity_received": item.quantity_received,
                    "remaining_quantity": item.remaining_quantity(),
                    "unit_cost": item.unit_cost,
                }
            )
        return initial

    def render_receipt_page(
        self,
        request,
        order,
        receipt_form,
        item_formset,
    ):
        context = self.get_context(
            order=order,
            receipt_form=receipt_form,
            item_formset=item_formset,
        )
        return self.render_page(
            request=request,
            context=context,
            full_template="purchase/receive_goods.html",
            partial_template="purchase/parts/receive_goods_content.html",
        )

    def get(self, request, order_id):
        order = self.get_order(order_id)
        if order.status not in (
            PurchaseOrder.Status.ORDERED,
            PurchaseOrder.Status.PARTIAL,
        ):
            messages.error(request, "This purchase order is not ready to receive.")
            return redirect("purchase:view_purchase_orders")

        receipt_form = GoodsReceiptForm()
        item_formset = GoodsReceiptLineFormSet(
            prefix="items",
            initial=self.get_initial_items(order),
        )
        return self.render_receipt_page(
            request,
            order,
            receipt_form,
            item_formset,
        )

    def post(self, request, order_id):
        order = self.get_order(order_id)
        initial_items = self.get_initial_items(order)
        receipt_form = GoodsReceiptForm(request.POST)
        item_formset = GoodsReceiptLineFormSet(
            request.POST,
            prefix="items",
            initial=initial_items,
        )

        if receipt_form.is_valid() and item_formset.is_valid():
            try:
                receipt = receive_purchase_order(
                    membership=self.membership,
                    order_id=order.pk,
                    note=receipt_form.cleaned_data["note"],
                    received_items=item_formset.cleaned_data,
                )
            except ValidationError as error:
                receipt_form.add_error(None, " ".join(error.messages))
            else:
                messages.success(
                    request,
                    f"Goods receipt GR-{receipt.pk} was recorded and inventory updated.",
                )
                return redirect("purchase:view_purchase_orders")

        return self.render_receipt_page(
            request,
            order,
            receipt_form,
            item_formset,
        )
