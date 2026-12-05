from django.db import models
import uuid
from django.conf import settings


class Business(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=150)
    currency_code = models.CharField(max_length=3, default='GYD')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    def clean(self): #to implement
        pass

    def get_active_members(self):
        pass

    def get_low_stock_products(self):
        pass

    def deactivate(self):
        self.is_active = False
        self.save()

class BusinessMembership(models.Model):

    class role(models.TextChoices):
        OWNER = 'owner', 'Owner'
        MANAGER = 'manager', 'Manager'
        CASHIER = 'cashier', 'Cashier'
        INVENTORY_CLERK = 'inventory_clerk', 'Inventory Clerk'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="business_memberships")
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="memberships")
    role = models.CharField(max_length=20, choices=role.choices, default=role.CASHIER)
                                 
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'business'], name='unique_user_business')
        ]

    def __str__(self):
        return f"{self.user.username} - {self.business.name} ({self.get_role_display()})"

    def clean(self): #to implement
        pass    

    def deactivate(self):
        self.is_active = False
        self.save()


    def can(self, permission): 
        from authorization.services import AuthorizationService

        auth_service = AuthorizationService(self).can(permission)

        return auth_service
