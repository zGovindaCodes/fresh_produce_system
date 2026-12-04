from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import render
from django.views import View

from authorization.services import get_module_permissions
from business.services import get_active_membership
from dashboard.services import get_dashboard_menu_permissions


class CustomerBaseView(LoginRequiredMixin, View):
    """
    Base class for every customer page.

    Same pattern as ProductBaseView / SalesBaseView:
      1. find the user's active business membership
      2. load the CUSTOMER_* permissions (view, add, edit, delete, deactivate)
      3. render either the full page or only the content part (AJAX)
    """

    def dispatch(self, request, *args, **kwargs):

        if not request.user.is_authenticated:
            return self.handle_no_permission()

        self.membership = get_active_membership(request)

        if self.membership is None:
            raise PermissionDenied("No active business membership.")

        self.business = self.membership.business

        # e.g. {"view": True, "add": True, "edit": False, ...}
        self.user_permissions = get_module_permissions(self.membership, "CUSTOMER")

        return super().dispatch(request, *args, **kwargs)

    def check_permission(self, action):
        """Raise 403 if the user cannot do this action (e.g. "add")."""

        if not self.user_permissions.get(action, False):
            raise PermissionDenied("You do not have permission to perform this action.")

    def is_ajax(self):
        return self.request.headers.get("X-Requested-With") == "XMLHttpRequest"

    def get_context(self, **kwargs):

        # Sidebar menu permissions are merged in so base.html can show the menus
        menu_permissions = get_dashboard_menu_permissions(self.membership)

        context = {
            "membership": self.membership,
            "business": self.business,
            "permissions": self.user_permissions | menu_permissions,
        }

        context.update(kwargs)

        return context

    def render_page(self, full_template, partial_template, **kwargs):
        """
        Full page on a normal visit.
        Only the content part when loaded by the secondary menu (AJAX).
        """

        context = self.get_context(**kwargs)

        template = partial_template if self.is_ajax() else full_template

        return render(self.request, template, context)
