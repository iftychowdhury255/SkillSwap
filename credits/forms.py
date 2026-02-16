from django import forms


class CreditRequestForm(forms.Form):
    """Form for users to request additional credits from admin"""
    
    amount = forms.IntegerField(
        min_value=1,
        max_value=100,
        label="Credits Requested",
        help_text="How many credits do you need? (1-100)",
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter amount'
        })
    )
    
    reason = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Please explain why you need additional credits'
        }),
        label="Reason for Request",
        help_text="Please explain why you need additional credits"
    )
