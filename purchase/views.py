from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import render, redirect
from django.views import View

from authorization.permissions import Permission
from authorization.services import get_module_permissions, check_user_access_permission

from business.services import get_active_membership
from dashboard.services import get_dashboard_menu_permissions

from .models import PurchaseOrder
from .services import search_purchase_orders
from .forms import PurchaseOrderForm, PurchaseOrderItemFormSet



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
        purchase_orders = search_purchase_orders(membership=self.membership, search_query=search_query, status=status)
        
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
                from .services import create_purchase_order
                order= create_purchase_order(membership=self.membership, form=form, formset=formset)
            
            except ValidationError as error:
                form.add_error(None, " ".join(error.messages))

        else: 
            messages.success(request, "Puurchase order created successfully")
            return redirect("purchase:view_purchase_orders")

        context = self.get_context(form=form, formset=formset)
        
        return self.render_page(
            request=request,
            context=context,
            full_template="purchase/add_purchase_order.html",
            partial_template="purchase/parts/add_purchase_order_content.html"

        )






