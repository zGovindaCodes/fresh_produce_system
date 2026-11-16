###@Esham Williams - you should define db interaction methods here for users ###
## Create user - set business membership, role
## Deactivate users do not delete
## Edit user details
## check permissions first before any commits to save to db - use authorization package
###Ensure ACID 

from business.models import BusinessMembership

def get_users_for_business(membership):
        
    users = (
          BusinessMembership.objects.filter(
            business=membership.business,
            is_active=True
         )
        .select_related("user")
    )
    return users


    