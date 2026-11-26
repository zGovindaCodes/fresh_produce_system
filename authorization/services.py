from .roles import ROLE_PERMISSIONS
from .permissions import Permission
from django.core.exceptions import PermissionDenied

class AuthorizationService:

    def __init__(self, membership):

        self.membership = membership

    

    
    def can(self, permission):

        if not self.membership: #if self.membership is none:
            return False

        if not self.membership.is_active:
            return False

        if not self.membership.business.is_active:
            return False

        allowed_permissions = ROLE_PERMISSIONS.get(self.membership.role, set())
        
        return permission in allowed_permissions


    def can_any(self, *permissions): #returns only if one is true
        return any(self.can(permission) for permission in permissions)

    def can_all(self, *permissions):
        return all(self.can(permission) for permission in permissions)



def get_module_permissions(membership, module):

    prefix = f"{module.upper()}_"

    permissions = {}

    for permission in Permission:

        if permission.name.startswith(prefix):

            action = permission.name[len(prefix):].lower()

            permissions[action] = membership.can(permission)

    return permissions


def check_user_access_permission(membership, permission):

    #membership = get_active_membership(request)

    if membership is None:
        raise PermissionDenied("No active business membership.")

    if permission is None:
        raise PermissionDenied("No Permissions configured")

    if not membership.can(permission):
        raise PermissionDenied("You do not have permission to access this.")

    return True
        