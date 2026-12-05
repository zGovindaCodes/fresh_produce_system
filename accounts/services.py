from business.models import BusinessMembership
from business.services import get_active_membership
from django.core.exceptions import PermissionDenied
from authorization.permissions import Permission
from django.contrib.auth import get_user_model

User = get_user_model()


def check_user_access_permission(membership, permission):

    if membership is None:
        raise PermissionDenied("No active business membership.")

    if not membership.can(permission):
        raise PermissionDenied("You do not have permission to access this.")

    return True


def get_users_for_business(membership):

    if check_user_access_permission(membership, Permission.USER_VIEW):

        users = (
            BusinessMembership.objects.filter(
                business=membership.business
            )
            .select_related("user")
            .order_by("role", "user__username")
        )
        return users


def add_user_to_business(membership, username, email, password, role, first_name="", last_name="", phone_number=""):

    check_user_access_permission(membership, Permission.USER_ADD)

    valid_roles = {
        "manager",
        "owner",
        "cashier",
        "inventory_clerk",
    }
    if role not in valid_roles:
        raise ValueError("Select a valid role.")

    if not username:
        raise ValueError("A username is required.")
    if not email:
        raise ValueError("An email address is required.")
    if not password:
        raise ValueError("A password is required.")

    if User.objects.filter(username=username).exists():
        raise ValueError("A user with that username already exists.")

    if User.objects.filter(email=email).exists():
        raise ValueError("A user with that email already exists.")

    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
        first_name=first_name,
        last_name=last_name,
    )

    if hasattr(user, "phone_number"):
        user.phone_number = phone_number
        user.save()

    BusinessMembership.objects.create(
        user=user,
        business=membership.business,
        role=role,
    )

    return user


def edit_user_in_business(membership, member_id, username, email, role, first_name="", last_name="", phone_number=""):

    check_user_access_permission(membership, Permission.USER_EDIT)

    member = BusinessMembership.objects.select_related("user").get(
        id=member_id,
        business=membership.business,
    )

    user = member.user

    valid_roles = {
        "owner",
        "manager",
        "cashier",
        "inventory_clerk",  
    }
    if role not in valid_roles:
        raise ValueError("Select a valid role.")
    if member.role == "owner":
        role = "owner"

    if not username:
        raise ValueError("A username is required.")
    if not email:
        raise ValueError("An email address is required.")

    if User.objects.filter(username=username).exclude(pk=user.pk).exists():
        raise ValueError("A user with that username already exists.")

    if User.objects.filter(email=email).exclude(pk=user.pk).exists():
        raise ValueError("A user with that email already exists.")

    user.username = username
    user.email = email
    user.first_name = first_name
    user.last_name = last_name
    if hasattr(user, "phone_number"):
        user.phone_number = phone_number
    user.save()

    member.role = role
    member.save()

    return member


def deactivate_user_in_business(membership, member_id):

    check_user_access_permission(membership, Permission.USER_DEACTIVATE)

    member = BusinessMembership.objects.select_related("user").get(
        id=member_id,
        business=membership.business,
    )

    if member.role == "owner":
        raise PermissionDenied("Cannot deactivate the owner.")

    member.is_active = False
    member.save()

    return member


def delete_user_from_business(membership, member_id):

    check_user_access_permission(membership, Permission.USER_DELETE)

    member = BusinessMembership.objects.select_related("user").get(
        id=member_id,
        business=membership.business,
    )

    if member.role == "owner":
        raise PermissionDenied("Cannot delete the owner.")

    user = member.user
    member.delete()

    if not BusinessMembership.objects.filter(user=user).exists():
        user.delete()

    return True
