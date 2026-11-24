from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import render
from django.views import View

from business.services import get_active_membership
from authorization.services import get_module_permissions
from dashboard.services import get_dashboard_menu_permissions


class ProductBaseView(LoginRequiredMixin, View):

    def dispatch(self, request, *args, **kwargs):

        if not request.user.is_authenticated:
            return self.handle_no_permission()

        self.membership = get_active_membership(request)

        self.business = self.membership.business

        self.user_permissions = get_module_permissions(
            self.membership,
            "PRODUCT"
        )

        return super().dispatch(request, *args, **kwargs)
    

    def check_permission(self, permission):

        if not self.user_permissions.get(permission, False):
            raise PermissionDenied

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


    def render_page(self, full_template, partial_template, **kwargs):

        context = self.get_context(**kwargs)

        if self.request.headers.get(
            "X-Requested-With"
        ) == "XMLHttpRequest":

            template = partial_template

        else:
            template = full_template

        return render(self.request, template, context)