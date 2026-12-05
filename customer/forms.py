from django import forms

from .models import Customer


class CustomerForm(forms.ModelForm):
    """
    Form used by the Add Customer and Edit Customer pages,
    and by the Add Customer modal (on the customer list and in the POS).
    """

    class Meta:
        model = Customer
        fields = ["name", "phone", "email", "address", "is_active"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "address": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, business=None, **kwargs):
        super().__init__(*args, **kwargs)

        # The business is needed to check for duplicate phone numbers
        self.business = business

    def clean(self):
        cleaned = super().clean()

        phone = cleaned.get("phone", "").strip()

        if phone and self.business:

            # Look for another customer in this business with the same phone
            duplicate = Customer.objects.filter(business=self.business, phone=phone)

            # When editing, ignore the customer being edited
            if self.instance.pk:
                duplicate = duplicate.exclude(pk=self.instance.pk)

            if duplicate.exists():
                self.add_error("phone", "A customer with this phone number already exists.")

        return cleaned
