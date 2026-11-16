#makes permission available in templates

from business.services import get_active_membership

from .permissions import Permission
from .services import AuthorizationService


def authorization_context(request):

    if not request.user.is_authenticated:
        return {}

    membership = get_active_membership(request)

    if membership is None:
        return {}

    auth = AuthorizationService(membership)

    return {
        "access": {
            "products": auth.can(Permission.PRODUCT_VIEW),
            "users": auth.can(Permission.USER_VIEW),
            "inventory": auth.can(Permission.INVENTORY_VIEW),
            "sales": auth.can(Permission.SALES_VIEW),
            "pos": auth.can(Permission.POS_USE),
            "reports": auth.can(Permission.REPORT_SALES),
        }
    }