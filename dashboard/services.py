def get_dashboard_menu_permissions(membership):
    from .views import DashboardView

    return{
        action:membership.can(permission)
        for action, permission in DashboardView.menu_permissions.items()
    }
