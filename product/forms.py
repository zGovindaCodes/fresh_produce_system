from django.forms import ModelForm
from .models import Product, Category, UnitOfMeasure

class ProductForm(ModelForm):
    class Meta:
        model = Product

        fields = [
            "name",
            "sku",
            "category",
            "Unit_Of_Measure",
            "selling_price",
            "cost_price",
            "reorder_level",
            "is_active"
        ]

    def __init__(self, *args, business=None, **kwargs):
        super().__init__(*args, **kwargs)

        if business is not None:
            self.fields["category"].queryset = Category.objects.filter(business=business)
            self.fields["Unit_Of_Measure"].queryset =UnitOfMeasure.objects.all()

            self.fields["cost_price"].required = False
            self.fields["reorder_level"].required = False

    def clean_cost_price(self):
        value = self.cleaned_data.get("cost_price")
        return value if value is not None else 0

    def clean_reorder_level(self):
        value = self.cleaned_data.get("reorder_level")
        return value if value is not None else 0

