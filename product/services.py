
from business.models import BusinessMembership
from business.services import get_active_membership
from django.core.exceptions import PermissionDenied
from authorization.permissions import Permission
from .models import Product

 

#query all users 
def get_products_for_business(membership):

    from authorization.services import check_user_access_permission

    if(check_user_access_permission(membership, Permission.PRODUCT_VIEW)):
        
        products = (
            Product.objects.filter(
                business=membership.business,
                is_active=True
            )
            .select_related("category","Unit_Of_Measure")
        )
        return products

#add product

def add_product_to_business():

    pass

#edit product

#deactivate product