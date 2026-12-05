from decimal import Decimal

from django import forms
from django.core.exceptions import ValidationError
from django.forms import BaseFormSet, formset_factory, inlineformset_factory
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
    formset=BasePurchaseOrderItemFormSet,
    extra=0,
    min_num=1,
    validate_min=True,
    can_delete=True,
)


class GoodsReceiptLineForm(forms.Form):
    order_item_id = forms.UUIDField(widget=forms.HiddenInput)
    quantity_received = forms.DecimalField(
        required=False,
        min_value=0,
        max_digits=8,
        decimal_places=2,
        widget=forms.NumberInput(
            attrs={"class": "form-control", "min": "0", "step": "0.01"}
        ),
    )
    unit_cost = forms.DecimalField(
        min_value=0,
        max_digits=8,
        decimal_places=2,
        widget=forms.NumberInput(
            attrs={"class": "form-control", "min": "0", "step": "0.01"}
        ),
    )

    def clean_quantity_received(self):
        return self.cleaned_data.get("quantity_received") or Decimal("0.00")


class BaseGoodsReceiptLineFormSet(BaseFormSet):
    def clean(self):
        super().clean()
        if any(self.errors):
            return

        seen_order_items = set()
        has_received_quantity = False
        for form in self.forms:
            order_item_id = form.cleaned_data["order_item_id"]
            if order_item_id in seen_order_items:
                raise ValidationError(
                    "A purchase order item can only appear once per receipt."
                )
            seen_order_items.add(order_item_id)
            if form.cleaned_data["quantity_received"] > 0:
                has_received_quantity = True

        if not has_received_quantity:
            raise ValidationError(
                "Enter a received quantity for at least one item."
            )


GoodsReceiptLineFormSet = formset_factory(
    GoodsReceiptLineForm,
    formset=BaseGoodsReceiptLineFormSet,
    extra=0,
)


class GoodsReceiptForm(forms.Form):
    note = forms.CharField(
        required=False,
        widget=forms.Textarea(
            attrs={"class": "form-control", "rows": 3}
        ),
    )
