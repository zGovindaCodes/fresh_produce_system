from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render

from business.models import BusinessMembership
from business.services import get_active_membership


@login_required
def view_users(request):

    membership = get_active_membership(request)

    if membership is None:
        raise PermissionDenied(
            "No active business membership."
        )

    if not membership.can("users.view"):
        raise PermissionDenied(
            "You do not have permission to view users."
        )
    ''' Moved Queries to accounts/services.py
    users = ( 
        BusinessMembership.objects
        .filter(
            business=membership.business,
            is_active=True
        )
        .select_related("user")
    )
    '''
    
    from .services import get_users_for_business

    users = get_users_for_business(membership)

    from authorization.permissions import Permission
    user_permissions = {
        "view": membership.can(Permission.USER_VIEW),
        "add": membership.can(Permission.USER_ADD),
        "edit": membership.can(Permission.USER_EDIT),
        "delete": membership.can(Permission.USER_DELETE),
        "deactivate": membership.can(Permission.USER_DEACTIVATE),
    }

    context = {
        "users": users,
        "membership": membership,
        "business": membership.business,
        "permissions": user_permissions
    }

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        template = "accounts/parts/view_users_content.html"
    else:
        template = "accounts/view_users.html"

    return render(request, template, context)