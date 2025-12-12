from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, Product, Purchase


class CustomUserCreationForm(UserCreationForm):
    """Registration form for custom user"""
    email = forms.EmailField(required=True)

    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].help_text = 'Required. 150 characters or fewer.'
        self.fields['password1'].help_text = 'Your password must be at least 8 characters.'
        self.fields['password2'].help_text = 'Enter the same password for verification.'


class ProductForm(forms.ModelForm):
    """Form for creating/editing products (admin only)"""
    class Meta:
        model = Product
        fields = ['name', 'description', 'price', 'image', 'quantity']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class PurchaseForm(forms.Form):
    """Form for purchasing products"""
    quantity = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'type': 'number',
            'min': '1',
        })
    )
