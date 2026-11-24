
from business.models import BusinessMembership
from business.services import get_active_membership
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404
from authorization.permissions import Permission
from .models import Product, UnitOfMeasure
from authorization.services import check_user_access_permission, get_module_permissions

 

#query all users 
def get_products_for_business(membership):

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

'''
#edit product
@transaction.atomic
def update_product(membership, product, form):

    check_user_access_permission(membership,Permission.PRODUCT_EDIT)

    if (product.business_id != membership.business_id):
        raise PermissionDenied(
            "You cannot modify this product."
        )

    if not form.is_valid():
        raise ValueError("Invalid product form.")

    updated_product = form.save(commit=False)

    updated_product.business = membership.business

    updated_product.save()

    form.save_m2m()

    return updated_product
'''

#deactivate product

def delete_product_for_business(membership, product_id):

    if(not check_user_access_permission(membership, Permission.PRODUCT_DELETE)):
        raise PermissionDenied("you are not allowed to delete products")

    product = get_object_or_404(Product,id=product_id,business=membership.business, is_active=True)

    product.deactivate()

    return product




from django.db.models import Count, Q
from .models import Category


def get_categories_for_business(membership):

    categories = (
        Category.objects.filter(
            business=membership.business,
            #is_active=True
        )
        .select_related("business")
        .annotate(
            product_count=Count("product_category")
        )
        .order_by("name")
    )

    return categories


    
def delete_category_for_business(membership, category_id):

    if(not check_user_access_permission(membership, Permission.CATEGORY_DELETE)):
        raise PermissionDenied("you are not allowed to delete categories")

    category = get_object_or_404(Category,id=category_id,business=membership.business, is_active=True)

    category.deactivate()

    return category


def get_units_of_measure(membership):

    permissions = get_module_permissions(
        membership, "PRODUCT"
    )

    if not permissions["view"]:
        raise PermissionDenied

    units = (
        UnitOfMeasure.objects.all()
        .annotate(
            product_count=Count(
                "uom",
                filter=Q(uom__business=membership.business)
            )
        )
        .order_by("name")
    )

    return units

    

