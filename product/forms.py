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
            "image",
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


from django import forms
from .models import Category, UnitOfMeasure

class CategoryForm(forms.ModelForm):

    class Meta:
        model = Category
        fields = ["name", "is_active"]

    def __init__(self, *args, business, **kwargs):

        super().__init__(*args, **kwargs)

        self.business = business
        self.instance.business = business

    def clean_name(self):

        name = self.cleaned_data["name"].strip()

        categories = Category.objects.filter(
            business=self.business,
            name__iexact=name
        )

        # Exclude the category currently being edited
        if not self.instance._state.adding:

            categories = categories.exclude(
                pk=self.instance.pk
            )

        if categories.exists():

            raise forms.ValidationError(
                "This category already exists."
            )

        return name

    def clean_is_active(self):

        is_active = self.cleaned_data["is_active"]

        # Prevent deactivation if active products exist
        if not is_active and not self.instance._state.adding:

            if self.instance.product_category.filter(
                is_active=True
            ).exists():

                raise forms.ValidationError(
                    "Cannot deactivate a category containing active products."
                )

        return is_active



class UnitOfMeasureForm(forms.ModelForm):

    DIMENSION_CHOICES = [
        ("mass", "Mass"),
        ("count", "Count"),
        ("volume", "Volume"),
        ("length", "Length"),
    ]

    dimension = forms.ChoiceField(
        choices=DIMENSION_CHOICES
    )

    class Meta:

        model = UnitOfMeasure

        fields = [
            "name",
            "code",
            "dimension",
            "precision"
        ]

    def clean_code(self):

        code = self.cleaned_data["code"].strip().upper()

        units = UnitOfMeasure.objects.filter(
            code__iexact=code
        )

        # Exclude the unit currently being edited
        if not self.instance._state.adding:

            units = units.exclude(
                pk=self.instance.pk
            )

        if units.exists():

            raise forms.ValidationError(
                "This unit code already exists."
            )

        return code

    def clean(self):

        cleaned_data = super().clean()

        if not self.instance._state.adding:

            original = UnitOfMeasure.objects.get(
                pk=self.instance.pk
            )

            # Prevent measurement behaviour from changing
            # while products are using this unit.
            if original.uom.exists():

                for field in ["dimension", "precision"]:

                    if (
                        field in cleaned_data
                        and cleaned_data[field] != getattr(original, field)
                    ):

                        self.add_error(
                            field,
                            "This field cannot be changed while "
                            "products are using this unit."
                        )

        return cleaned_data

