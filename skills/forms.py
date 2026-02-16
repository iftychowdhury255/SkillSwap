from django import forms
from .models import Skill, SkillOffer, SkillRequest
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, Field

class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Python Programming'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Brief description of the skill'}),
        }


class SkillOfferForm(forms.ModelForm):
    skill_name = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter new skill or select existing one'
        }),
        help_text="If skill doesn't exist, it will be created"
    )
    
    class Meta:
        model = SkillOffer
        fields = ['skill', 'title', 'description', 'experience_level', 'available_times']
        widgets = {
            'skill': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Teach Python for Web Development'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe what you will teach...'}),
            'experience_level': forms.Select(attrs={'class': 'form-select'}),
            'available_times': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Weekends, Evening 6-8 PM'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['skill'].required = False
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.add_input(Submit('submit', 'Create Offer', css_class='btn btn-primary'))
    
    def clean(self):
        cleaned_data = super().clean()
        skill = cleaned_data.get('skill')
        skill_name = cleaned_data.get('skill_name')
        
        if not skill and not skill_name:
            raise forms.ValidationError("Please select an existing skill or enter a new skill name.")
        
        if skill_name:
            skill, created = Skill.objects.get_or_create(name=skill_name.strip())
            cleaned_data['skill'] = skill
        
        return cleaned_data


class SkillRequestForm(forms.ModelForm):
    skill_name = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter new skill or select existing one'
        }),
        help_text="If skill doesn't exist, it will be created"
    )
    
    class Meta:
        model = SkillRequest
        fields = ['skill', 'title', 'reason', 'desired_level', 'preferred_times']
        widgets = {
            'skill': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Want to Learn Python Basics'}),
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Why do you want to learn this?'}),
            'desired_level': forms.Select(attrs={'class': 'form-select'}),
            'preferred_times': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Weekdays, Morning 9-11 AM'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['skill'].required = False
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.add_input(Submit('submit', 'Create Request', css_class='btn btn-success'))
    
    def clean(self):
        cleaned_data = super().clean()
        skill = cleaned_data.get('skill')
        skill_name = cleaned_data.get('skill_name')
        
        if not skill and not skill_name:
            raise forms.ValidationError("Please select an existing skill or enter a new skill name.")
        
        if skill_name:
            skill, created = Skill.objects.get_or_create(name=skill_name.strip())
            cleaned_data['skill'] = skill
        
        return cleaned_data


# Note: Match model and MatchResponseForm have been moved to the exchange app.
# See exchange/forms.py for match-related forms.