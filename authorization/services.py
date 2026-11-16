from .roles import ROLE_PERMISSIONS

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

        