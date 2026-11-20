from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied

from business.services import get_active_membership
from .services import AuthorizationService


class BusinessPermissionMixin(LoginRequiredMixin):

    required_permission = None

##Always call this method before any other method in any View Render ##
    def dispatch(self, request, *args, **kwargs): 

        if not request.user.is_authenticated: ##check authentication
            return self.handle_no_permission() #Django handles permission denied

        self.membership = get_active_membership(request)

        if self.membership is None:         #check if membership not set
            raise PermissionDenied(
                "No active business membership."
            )
        
        self.authorization = AuthorizationService(self.membership)

        if self.required_permission is not None:  #check role and permission

            #auth = AuthorizationService(self.membership)

            if not self.authorization.can(self.required_permission):
                raise PermissionDenied(
                    "You do not have permission."
                )

        return super().dispatch(request, *args, **kwargs) 