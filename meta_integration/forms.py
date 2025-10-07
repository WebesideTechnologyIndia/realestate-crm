from django import forms
from .models import MetaAdAccount

class MetaAdAccountForm(forms.ModelForm):
    class Meta:
        model = MetaAdAccount
        fields = ['name', 'ad_account_id', 'access_token', 'app_id', 'app_secret']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'My Ad Account'}),
            'ad_account_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '123456789'}),
            'access_token': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'app_id': forms.TextInput(attrs={'class': 'form-control'}),
            'app_secret': forms.TextInput(attrs={'class': 'form-control'}),
        }