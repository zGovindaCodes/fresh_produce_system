###@Esham Williams - you should define db interaction methods here for users ###
## Create user - set business membership, role
## Deactivate users do not delete
## Edit user details
## check permissions first before any commits to save to db - use authorization package
###Ensure ACID 

from business.models import BusinessMembership
from business.services import get_active_membership
from django.core.exceptions import PermissionDenied
from authorization.permissions import Permission



def check_user_access_permission(membership, permission):

    #membership = get_active_membership(request)

    if membership is None:
        raise PermissionDenied(
            "No active business membership."
        )

    if not membership.can(permission):
        raise PermissionDenied(
            "You do not have permission to access this."
        )

    return True
 

#query all users 
def get_users_for_business(membership):

    if(check_user_access_permission(membership, Permission.USER_VIEW)):
        
        users = (
            BusinessMembership.objects.filter(
                business=membership.business,
                is_active=True
            )
            .select_related("user")
        )
        return users

#add user
#first  check permissions then get user details then get business id, set role, -> add
def add_user_to_business():

    pass
    