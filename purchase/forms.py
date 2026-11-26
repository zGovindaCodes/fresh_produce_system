from django import forms
from django.forms import inlineformset_factory
from django.forms.models import BaseInlineFormSet

from product.models import Product
from supplier.models import Supplier

from .models import PurchaseOrder, PurchaseOrderItem


class PurchaseOrderForm(forms.ModelForm):
    class Meta:
        model = PurchaseOrder
        fields = ["supplier"]

    def __init__(self, *args, business, **kwargs):
        super().__init__(*args, **kwargs)
        self.business = business

        self.fields["supplier"].queryset = (
            Supplier.objects.filter(business=business, is_active=True)
            .order_by("name")
        )
        # Fixed: proper dict key-value syntax instead of a set
        self.fields["supplier"].widget.attrs.update({
            "class": "form-select"
        })


class PurchaseOrderItemForm(forms.ModelForm):
    class Meta:
        model = PurchaseOrderItem
        fields = ["product", "quantity_ordered", "unit_cost"]
        widgets = {
            "product": forms.Select(attrs={"class": "form-select"}),
            "quantity_ordered": forms.NumberInput(
                attrs={"class": "form-control", "min": "0.01", "step": "0.01"}
            ),
            "unit_cost": forms.NumberInput(
                attrs={"class": "form-control", "min": "0.00", "step": "0.01"}
            ),
        }

    # Fixed: un-indented out of Meta so it belongs to PurchaseOrderItemForm
    def __init__(self, *args, business, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].queryset = (
            Product.objects.filter(business=business, is_active=True)
            .order_by("name")
        )

class BasePurchaseOrderItemFormSet(BaseInlineFormSet):

    def clean(self):

        super().clean()

        if any(self.errors):
            return

        products = set()

        for form in self.forms:

            if not form.cleaned_data:
                continue

            if form.cleaned_data.get("DELETE"):
                continue

            product = form.cleaned_data.get("product")

            if product is None:
                continue

            if product.pk in products:

                form.add_error(
                    "product",
                    "This product is already included in the order."
                )

            products.add(product.pk)

# Fixed: first argument is the parent Model (PurchaseOrder), not PurchaseOrderForm
PurchaseOrderItemFormSet = inlineformset_factory(
    PurchaseOrder, #parent
    PurchaseOrderItem, #child
    form=PurchaseOrderItemForm,
    formset=BaseInlineFormSet,
    extra=0,
    min_num=1,
    validate_min=True,
    can_delete=True,
)
