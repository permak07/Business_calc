from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Client

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ['name', 'email', 'phone', 'address', 'tax_number', 'notes', 'custom_data']
        widgets = {
            'custom_data': forms.Textarea(attrs={'rows': 5, 'placeholder': '{"ключ": "значение"}'}),
        }