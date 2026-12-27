from django import forms
from products.models import Product


class ProductForm(forms.ModelForm):
    # Use the existing Product model fields in the admin form.

    class Meta:
        model = Product

        # These fields will appear in the Add/Edit Product form.
        fields = ['name', 'category', 'description', 'price', 'image']

        # Add CSS classes to make the form look consistent.
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter product name'
            }),

            'category': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Men or Women'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter product description'
            }),

            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter product price'
            }),
        }