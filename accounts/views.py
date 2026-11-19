from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render

from business.models import BusinessMembership
from business.services import get_active_membership
from authorization.permissions import Permission
from authorization.services import get_module_permissions
from .services import get_users_for_business


@login_required
def view_users(request):


    membership = get_active_membership(request)
    
    users = get_users_for_business(membership)

    # 1 juust call get_module_permissions for whichever module: user, inventory, product...etc
    user_permissions = get_module_permissions(membership, "USER")

    ''' #2 tmw - use #1
    user_permissions = { 
        "view": membership.can(Permission.USER_VIEW),
        "add": membership.can(Permission.USER_ADD),
        "edit": membership.can(Permission.USER_EDIT),
        "delete": membership.can(Permission.USER_DELETE),
        "deactivate": membership.can(Permission.USER_DEACTIVATE),
    }
    '''
    if(not user_permissions['view']):
        raise PermissionDenied
    else:
        context = {
            "users": users,
            "membership": membership,
            "business": membership.business,
            "permissions": user_permissions
        }
        #print("userP:", user_permissions)

        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            template = "accounts/parts/view_users_content.html"
        else:
            template = "accounts/view_users.html"

        return render(request, template, context)


@login_required
def add_user(request):

    membership = get_active_membership(request)
    users = get_users_for_business(membership)

    from .services import add_user_to_business
    add_user_to_business()

    # 1 juust call get_module_permissions for whichever module: user, inventory, product...etc
    user_permissions = get_module_permissions(membership, "USER")

    if(not user_permissions['add']):
        raise PermissionDenied

    else:
        context = {
            "users": users,
            "membership": membership,
            "business": membership.business,
            "permissions": user_permissions
        }
        #print("userP:", user_permissions)

        #return the parts contents if the request was called from ajax js function
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            template = "accounts/parts/add_user_content.html"
        else:
            template = "accounts/add_user.html"

        return render(request, template, context)