from django import forms
from .models import Match


class MatchCreationForm(forms.ModelForm):
    """Form to create a new match/exchange request"""
    
    class Meta:
        model = Match
        fields = ['notes']
        widgets = {
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Add a message or notes for the other person...'
            }),
        }


class MatchResponseForm(forms.ModelForm):
    """Form to accept, reject, or complete a match"""
    
    class Meta:
        model = Match
        fields = ['status', 'notes']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 3,
                'placeholder': 'Add any final notes...'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filter status choices based on current status
        if self.instance and self.instance.pk:
            current_status = self.instance.status
            if current_status == 'pending':
                self.fields['status'].choices = [
                    ('accepted', 'Accept Match'),
                    ('rejected', 'Decline Match'),
                ]
            elif current_status == 'accepted':
                self.fields['status'].choices = [
                    ('completed', 'Mark as Completed'),
                    ('canceled', 'Cancel Match'),
                ]
            else:
                self.fields['status'].widget = forms.HiddenInput()
