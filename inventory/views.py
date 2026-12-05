from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.db.models import F
from django.shortcuts import redirect, render
from django.views import View

from authorization.permissions import Permission
from authorization.services import check_user_access_permission, get_module_permissions
from business.services import get_active_membership
from dashboard.services import get_dashboard_menu_permissions

from .forms import InventoryAdjustmentForm
from .services import (
    adjust_stock,
    get_stock_levels_for_business,
    get_stock_movements_for_business,
)


class InventoryBaseView(LoginRequiredMixin, View):
    required_permission = None

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()

        self.membership = get_active_membership(request)
        check_user_access_permission(self.membership, self.required_permission)
        self.business = self.membership.business
        self.user_permissions = get_module_permissions(
            self.membership,
            "INVENTORY",
        )
        return super().dispatch(request, *args, **kwargs)

    def get_context(self, **kwargs):
        context = {
            "membership": self.membership,
            "business": self.business,
            "permissions": (
                self.user_permissions
                | get_dashboard_menu_permissions(self.membership)
            ),
        }
        context.update(kwargs)
        return context

    def render_page(self, request, context, full_template, partial_template):
        template = (
            partial_template
            if request.headers.get("X-Requested-With") == "XMLHttpRequest"
            else full_template
        )
        return render(request, template, context)


class InventoryStockListView(InventoryBaseView):
    required_permission = Permission.INVENTORY_VIEW

    def get(self, request):
        search_query = request.GET.get("q", "").strip()
        low_stock = request.GET.get("low_stock") == "1"
        products = get_stock_levels_for_business(
            self.membership,
            search_query=search_query,
            low_stock=low_stock,
        )
        all_products = get_stock_levels_for_business(self.membership)
        context = self.get_context(
            products=products,
            search_query=search_query,
            low_stock=low_stock,
            low_stock_count=all_products.filter(
                stock_on_hand__lte=F("reorder_level")
            ).count(),
            total_products=all_products.count(),
            recent_movements=get_stock_movements_for_business(
                self.membership
            )[:8],
        )
        return self.render_page(
            request,
            context,
            "inventory/stock_list.html",
            "inventory/parts/stock_list_content.html",
        )


class StockMovementListView(InventoryBaseView):
    required_permission = Permission.INVENTORY_VIEW

    def get(self, request):
        context = self.get_context(
            movements=get_stock_movements_for_business(self.membership)[:100],
        )
        return self.render_page(
            request,
            context,
            "inventory/stock_movements.html",
            "inventory/parts/stock_movements_content.html",
        )


class StockAdjustmentView(InventoryBaseView):
    required_permission = Permission.INVENTORY_EDIT

    def get(self, request):
        initial = {}
        product_id = request.GET.get("product")
        if product_id:
            initial["product"] = product_id
        form = InventoryAdjustmentForm(
            business=self.business,
            initial=initial,
        )
        return self.render_form(request, form)

    def post(self, request):
        form = InventoryAdjustmentForm(
            request.POST,
            business=self.business,
        )
        if form.is_valid():
            try:
                adjust_stock(
                    membership=self.membership,
                    product_id=form.cleaned_data["product"].pk,
                    movement_type=form.cleaned_data["movement_type"],
                    quantity=form.cleaned_data["quantity"],
                    reason=form.cleaned_data["reason"],
                )
            except ValidationError as error:
                form.add_error(None, " ".join(error.messages))
            else:
                messages.success(request, "Inventory stock was updated.")
                return redirect("inventory:stock_list")

        return self.render_form(request, form)

    def render_form(self, request, form):
        context = self.get_context(form=form)
        return self.render_page(
            request,
            context,
            "inventory/stock_adjustment.html",
            "inventory/parts/stock_adjustment_content.html",
        )
