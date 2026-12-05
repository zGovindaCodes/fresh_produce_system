from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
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

        constraints = [
            models.UniqueConstraint(
                fields=["business", "name"],
                name="unique_category_per_business"
            )
        ]

    def clean(self):
        super().clean()

        if self.name:
            self.name = self.name.strip()

        if not self.name:
            raise ValidationError({
                "name": "Category name cannot be empty."
            })

        

    def deactivate(self):
        self.is_active=False
        self.save(update_fields=["is_active"])
                  

    def activate(self):
        self.is_active = True
        self.save(update_fields=['is_active'])


    def __str__(self):
        return self.name
    
        


class UnitOfMeasure(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=5, unique=True)
    name = models.CharField(max_length=100)
    dimension = models.CharField(max_length=100)
    precision = precision = models.DecimalField(max_digits=9,decimal_places=4,default=Decimal("0.0100"),validators=[MinValueValidator(Decimal("0.0001"))])

    
    def __str__(self):      
        return self.name

    def clean(self):
        super().clean()

        if self.code:
            self.code = self.code.strip().upper()

        if self.name:
            self.name = self.name.strip()

        errors = {}

        if not self.code:
            errors["code"] = "Unit code is required."

        if not self.name:
            errors["name"] = "Unit name is required."

        if errors:
            raise ValidationError(errors)

    def quantize(self, value):

        try:
            quantity = Decimal(str(value))
            increment = Decimal(str(self.precision))

            if increment <= 0:
                raise ValueError(
                    "Precision must be greater than zero."
                )

            return (
                quantity / increment
            ).quantize(
                Decimal("1"),
                rounding=ROUND_HALF_UP
            ) * increment

        except (InvalidOperation, TypeError) as exc:
            raise ValueError(
                "Invalid quantity."
            ) from exc


    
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
    business = models.ForeignKey(Business, on_delete=models.PROTECT, related_name = "product_business")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name = "product_category")
    Unit_Of_Measure = models.ForeignKey(UnitOfMeasure, on_delete=models.PROTECT, related_name="uom")
    selling_price = models.DecimalField(max_digits=7, decimal_places=2, validators=[MinValueValidator(Decimal("0.00"))])
    cost_price = models.DecimalField(max_digits=7, decimal_places=2, default=0.00, validators=[MinValueValidator(Decimal("0.00"))])
    reorder_level = models.DecimalField(max_digits= 7, decimal_places=2, validators=[MinValueValidator(Decimal("0.00"))])
    description = models.TextField(blank=True, default="")
    image = models.ImageField(upload_to="product_images/", blank=True, null=True)
    is_active = models.BooleanField(default=True)  

    
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["business", "sku"],
                name="unique_product_sku_per_business"
            )
        ]

    def clean(self):
        super().clean()

        errors = {}

        if self.name:
            self.name = self.name.strip()

        if self.sku:
            self.sku = self.sku.strip().upper()

        if not self.name:
            errors["name"] = "Product name is required."

        if not self.sku:
            errors["sku"] = "SKU is required."

        if self.category_id and self.business_id:

            if self.category.business_id != self.business_id:
                errors["category"] = (
                    "Category must belong to the "
                    "same business as the product."
                )

        if errors:
            raise ValidationError(errors)
        

    def deactivate(self):
        self.is_active = False
        self.save(update_fields=["is_active"])


    def activate(self):
        self.is_active = True
        self.save(update_fields=["is_active"])

    
    def __str__(self):
            return self.name


