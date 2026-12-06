from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from business.models import Business, BusinessMembership
from business.services import get_active_membership
from authorization.permissions import Permission
from authorization.services import get_module_permissions


def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard:dashboard_index")

    if request.method == "POST":
        form_data = {
            "first_name": request.POST.get("first_name", "").strip(),
            "last_name": request.POST.get("last_name", "").strip(),
            "username": request.POST.get("username", "").strip(),
            "email": request.POST.get("email", "").strip(),
            "business_name": request.POST.get("business_name", "").strip(),
        }
        password1 = request.POST.get("password1", "")
        password2 = request.POST.get("password2", "")
        User = get_user_model()

        error = None
        if not form_data["username"]:
            error = "A username is required."
        elif not form_data["email"]:
            error = "An email address is required."
        elif not form_data["business_name"]:
            error = "A business name is required."
        elif password1 != password2:
            error = "Passwords do not match."
        elif User.objects.filter(username=form_data["username"]).exists():
            error = "A user with that username already exists."
        elif User.objects.filter(email=form_data["email"]).exists():
            error = "A user with that email already exists."
        else:
            try:
                validate_password(password1)
            except ValidationError as exc:
                error = " ".join(exc.messages)

        if error:
            return render(request, "accounts/signup.html", {
                "error": error,
                "form_data": form_data,
            })

        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=form_data["username"],
                    email=form_data["email"],
                    password=password1,
                    first_name=form_data["first_name"],
                    last_name=form_data["last_name"],
                )
                business = Business.objects.create(name=form_data["business_name"])
                BusinessMembership.objects.create(
                    user=user,
                    business=business,
                    role="owner",
                )
        except IntegrityError:
            return render(request, "accounts/signup.html", {
                "error": "We could not create your account. Please try again.",
                "form_data": form_data,
            })

        login(request, user)
        request.session["active_business_id"] = str(business.id)
        messages.success(request, "Your account and business were created successfully.")
        return redirect("dashboard:dashboard_index")

    return render(request, "accounts/signup.html")


@login_required
def view_users(request):


    membership = get_active_membership(request)
    
    from .services import get_users_for_business

    users = get_users_for_business(membership)

    # 1 juust call get_module_permissions for whichever module: user, inventory, product...etc
    user_permissions = get_module_permissions(membership, "USER")
    from dashboard.services import get_dashboard_menu_permissions
        
    menu_permissions = get_dashboard_menu_permissions(membership)
    ''' #2 tmw - use #1
    user_permissions = { 
        "view": membership.can(Permission.USER_VIEW),
        "add": membership.can(Permission.USER_ADD),
        "edit": membership.can(Permission.USER_EDIT),
        "delete": membership.can(Permission.USER_DELETE),
        "deactivate": membership.can(Permission.USER_DEACTIVATE),
    }
    '''
    context = {
        "users": users,
        "membership": membership,
        "business": membership.business,
        "permissions": user_permissions | menu_permissions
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
    if membership is None:
        raise PermissionDenied("No active business membership.")

    user_permissions = get_module_permissions(membership, "USER")
    from dashboard.services import get_dashboard_menu_permissions
    menu_permissions = get_dashboard_menu_permissions(membership)

    if request.method == "POST":
        if not user_permissions.get("add", False):
            raise PermissionDenied("You do not have permission to add users.")

        from .services import add_user_to_business

        try:
            add_user_to_business(
                membership,
                username=request.POST.get("username", "").strip(),
                email=request.POST.get("email", "").strip(),
                password=request.POST.get("password", ""),
                role=request.POST.get("role", ""),
                first_name=request.POST.get("first_name", "").strip(),
                last_name=request.POST.get("last_name", "").strip(),
                phone_number=request.POST.get("phone_number", "").strip(),
            )
            messages.success(request, "User added successfully.")
            return redirect("accounts:view_users")
        except (PermissionDenied, ValueError) as exc:
            messages.error(request, str(exc))

    context = {
        "membership": membership,
        "business": membership.business,
        "permissions": user_permissions | menu_permissions,
        "roles": BusinessMembership._meta.get_field("role").choices,
    }

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        template = "accounts/parts/add_user_content.html"
    else:
        template = "accounts/add_user.html"

    return render(request, template, context)


def _user_context(request, member):
    membership = get_active_membership(request)
    if membership is None:
        raise PermissionDenied("No active business membership.")

    user_permissions = get_module_permissions(membership, "USER")
    from dashboard.services import get_dashboard_menu_permissions
    menu_permissions = get_dashboard_menu_permissions(membership)
    return membership, {
        "member": member,
        "membership": membership,
        "business": membership.business,
        "permissions": user_permissions | menu_permissions,
        "roles": BusinessMembership._meta.get_field("role").choices,
    }


@login_required
def edit_user(request, member_id):
    membership = get_active_membership(request)
    if membership is None:
        raise PermissionDenied("No active business membership.")

    member = get_object_or_404(
        BusinessMembership.objects.select_related("user"),
        pk=member_id,
        business=membership.business,
    )
    _, context = _user_context(request, member)

    if request.method == "POST":
        from .services import edit_user_in_business

        try:
            edit_user_in_business(
                membership,
                member_id,
                username=request.POST.get("username", "").strip(),
                email=request.POST.get("email", "").strip(),
                role=request.POST.get("role", member.role),
                first_name=request.POST.get("first_name", "").strip(),
                last_name=request.POST.get("last_name", "").strip(),
                phone_number=request.POST.get("phone_number", "").strip(),
            )
            messages.success(request, "User updated successfully.")
            return redirect("accounts:view_users")
        except (PermissionDenied, ValueError, BusinessMembership.DoesNotExist) as exc:
            messages.error(request, str(exc))

    template = (
        "accounts/parts/edit_user_content.html"
        if request.headers.get("X-Requested-With") == "XMLHttpRequest"
        else "accounts/edit_user.html"
    )
    return render(request, template, context)


@login_required
@require_POST
def deactivate_user(request, member_id):
    membership = get_active_membership(request)
    if membership is None:
        raise PermissionDenied("No active business membership.")

    member = get_object_or_404(
        BusinessMembership.objects.select_related("user"),
        pk=member_id,
        business=membership.business,
    )
    if member.role == "owner":
        messages.error(request, "The owner cannot be deactivated.")
        return redirect("accounts:view_users")
    if not member.is_active:
        messages.info(request, "This user is already inactive.")
        return redirect("accounts:view_users")

    from .services import deactivate_user_in_business

    try:
        deactivate_user_in_business(membership, member_id)
        messages.success(request, "User deactivated successfully.")
    except (PermissionDenied, ValueError) as exc:
        messages.error(request, str(exc))
    return redirect("accounts:view_users")


@login_required
def delete_user(request, member_id):
    membership = get_active_membership(request)
    if membership is None:
        raise PermissionDenied("No active business membership.")

    member = get_object_or_404(
        BusinessMembership.objects.select_related("user"),
        pk=member_id,
        business=membership.business,
    )
    _, context = _user_context(request, member)

    if request.method == "POST":
        from .services import delete_user_from_business

        try:
            delete_user_from_business(membership, member_id)
            messages.success(request, "User deleted successfully.")
            return redirect("accounts:view_users")
        except (PermissionDenied, ValueError) as exc:
            messages.error(request, str(exc))

    template = (
        "accounts/parts/delete_user_content.html"
        if request.headers.get("X-Requested-With") == "XMLHttpRequest"
        else "accounts/delete_user.html"
    )
    return render(request, template, context)