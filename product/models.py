from django.db import models
import uuid
from django.conf import settings

from business.models import Business

class Category(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name="product_category")
    name = models.CharField(max_length=50)
    is_active = models.BooleanField(default=True)

    class Meta: #Django spells categorys instead of categoriess
        verbose_name="Category"
        verbose_name_plural="Categories"

    def clean(self):
        pass

    def deactivate(self):
        self.is_active=False
        self.save()

    def __str__(self):
        return self.name
    
        


class UnitOfMeasure(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=5)
    name = models.CharField(max_length=100)
    dimension = models.CharField(max_length=100)
    precision = models.DecimalField(max_digits=9, decimal_places=4)

    def __str__(self):      
        return self.name

    def clean(self):
        pass

    def quantize(self):
        pass


    
    class ScaleAdapter():
        pass

        def read_weight(self):
            pass

        def tare(self):
            pass

        def check_weight(self):
            pass




                            
# update clasas diagram -> cost_price
    
class Product(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    sku = models.CharField(max_length=16)
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name = "product_business")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name = "product_category")
    Unit_Of_Measure = models.ForeignKey(UnitOfMeasure, on_delete=models.CASCADE, related_name="uom")
    selling_price = models.DecimalField(max_digits=7, decimal_places=2)
    cost_price = models.DecimalField(max_digits=7, decimal_places=2, default=0.00)
    reorder_level = models.DecimalField(max_digits= 4, decimal_places=2)
    is_active = models.BooleanField(default=True)   





