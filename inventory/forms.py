from decimal import Decimal

from django import forms

from product.models import Product

from .models import StockMovement


class InventoryAdjustmentForm(forms.Form):
    product = forms.ModelChoiceField(
        queryset=Product.objects.none(),
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    movement_type = forms.ChoiceField(
        choices=[
            choice
            for choice in StockMovement.MovementType.choices
            if choice[0] != StockMovement.MovementType.RECEIPT
        ],
        widget=forms.Select(attrs={"class": "form-select"}),
        label="Adjustment type",
    )
    quantity = forms.DecimalField(
        min_value=Decimal("0.0001"),
        max_digits=10,
        decimal_places=4,
        widget=forms.NumberInput(
            attrs={"class": "form-control", "min": "0.0001", "step": "0.0001"}
        ),
    )
    reason = forms.CharField(
        max_length=500,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3}),
    )

    def __init__(self, *args, business, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].queryset = Product.objects.filter(
            business=business,
            is_active=True,
        ).select_related("Unit_Of_Measure").order_by("name")

    def clean(self):
        cleaned_data = super().clean()
        product = cleaned_data.get("product")
        quantity = cleaned_data.get("quantity")
        movement_type = cleaned_data.get("movement_type")

        if product and quantity:
            precision = product.Unit_Of_Measure.precision
            if quantity % precision != Decimal("0"):
                self.add_error(
                    "quantity",
                    f"Quantity must be in increments of {precision}.",
                )

        if movement_type == StockMovement.MovementType.RECEIPT:
            self.add_error("movement_type", "Goods receipts use the receiving flow.")

        return cleaned_data
