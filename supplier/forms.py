from django import forms

from .models import Supplier


class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = ["name", "phone", "email", "is_active"]

    def __init__(self, *args, business=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.business = business

        self.fields["name"].widget.attrs.update({
            "class": "form-control",
            "placeholder": "Supplier name",
        })
        self.fields["phone"].widget.attrs.update({
            "class": "form-control",
            "placeholder": "+592xxxxxxx",
        })
        self.fields["email"].widget.attrs.update({
            "class": "form-control",
            "placeholder": "supplier@example.com",
        })
        self.fields["is_active"].widget.attrs.update({
            "class": "form-check-input",
        })

    def clean_name(self):
        name = self.cleaned_data["name"].strip()

        if not name:
            raise forms.ValidationError("Supplier name is required.")

        suppliers = Supplier.objects.filter(
            business=self.business,
            name__iexact=name,
        )

        if not self.instance._state.adding:
            suppliers = suppliers.exclude(pk=self.instance.pk)

        if suppliers.exists():
            raise forms.ValidationError("This supplier already exists.")

        return name
