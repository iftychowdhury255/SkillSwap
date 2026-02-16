from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    """Form to leave a review after a match"""
    rating = forms.TypedChoiceField(
        choices=[(i, f'{i} Stars') for i in range(1, 6)],
        coerce=int,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Rating'
    )
    
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Share your experience with this exchange...'
            }),
        }
