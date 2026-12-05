class BusinessPermission:



    def __init__(self, membership):
            
            self.membership = membership
            self.role = membership.role


    def can(self, permission):

        allowed_permissions = self.ROLE_PERMISSIONS.get(self.role, set())
        return permission in allowed_permissions

    def can_any(self, *permissions):
        return any(self.can(permission) for permission in permissions)

    def can_all(self, *permissions):
        return all(self.can(permission) for permission in permissions)





            
