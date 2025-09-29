# forms_app/forms.py
from django import forms
from .models import Lead
from django.contrib.auth.models import User
from properties_app.models import Property  # Import karo

class ManualLeadForm(forms.Form):
    name = forms.CharField(
        max_length=200, 
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter name'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter email'})
    )
    phone = forms.CharField(
        max_length=15, 
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter phone number'})
    )
    property_interest = forms.CharField(
        max_length=300, 
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 3 BHK in Mumbai'})
    )
    budget = forms.CharField(
        max_length=100, 
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 50-70 Lakhs'})
    )
    message = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Additional details...'})
    )
    source = forms.ChoiceField(
        choices=[
            ('walk_in', 'Walk-in'),
            ('phone', 'Phone Call'),
            ('whatsapp', 'WhatsApp'),
            ('reference', 'Reference'),
            ('website', 'Website'),
            ('social_media', 'Social Media'),
            ('other', 'Other'),
        ],
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    assign_to = forms.ModelChoiceField(
        queryset=User.objects.filter(groups__name='Sales'),
        required=False,
        empty_label="-- Assign Later --",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    # YEH NAYA FIELD ADD KIYA - Properties selection
    interested_properties = forms.ModelMultipleChoiceField(
        queryset=Property.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple(),
        help_text="Select properties customer is interested in"
    )

# forms_app/forms.py mein YEH NAYA FORM ADD KARO

class BulkLeadUploadForm(forms.Form):
    excel_file = forms.FileField(
        widget=forms.FileInput(attrs={'class': 'form-control', 'accept': '.xlsx,.xls,.csv'}),
        help_text="Upload Excel (.xlsx, .xls) or CSV file with lead data"
    )
    assign_to = forms.ModelChoiceField(
        queryset=User.objects.filter(groups__name='Sales'),
        required=False,
        empty_label="-- Don't Assign (Leave Unassigned) --",
        widget=forms.Select(attrs={'class': 'form-control'}),
        help_text="Optionally assign all imported leads to a sales agent"
    )