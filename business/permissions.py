class BusinessPermission:

    ROLE_PERMISSIONS = {
        "owner": {
            "dashboard.view",

            "users.view",
            "users.add",
            "users.edit",
            "users.delete",

            "customers.view",
            "customers.add",
            "customers.edit",
            "customers.delete",

            "product.view",
            "product.add",
            "product.edit",
            "product.delete",
            "product.adjust_stock",

            "inventory.view",
            "inventory.add",
            "inventory.edit",
            "inventory.delete",

            "reports.sales",
            "reports.inventory",
            "reports.financials",
            "reports.users",

        },

        "manager": {
            "dashboard.view",

        
           # "users.view",
           # "users.add",
           # "users.edit",

           "customers.view",
            "customers.add",
            "customers.edit",
            "customers.delete",

            "product.view",
            "product.add",
            "product.edit",

            "inventory.view",
            "inventory.add",
            "inventory.edit",

            "reports.sales",
            "reports.inventory",
        },

        "cashier": {
            "dashboard.view",

            "customers.view",
            "customers.add",
            "product.view",
            "pos.use",  
            "sales.view",
            "reports.sales",
        },
    }


    def __init__(self, membership):
            
            self.membership = membership
            self.role = membership.role


    def can(self, permission):

        allowed_permissions = self.ROLE_PERMISSIONS.get(self.role, set())
        return permission in allowed_permissions

    def can_any(self, *permissions): #returns only if one is true
        return any(self.can(permission) for permission in permissions)

    def can_all(self, *permissions):
        return all(self.can(permission) for permission in permissions)





            
