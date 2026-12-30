from django import forms
from .models import Resource


class ResourceForm(forms.ModelForm):

    class Meta:
        model = Resource

        fields = [
            'title',
            'description',
            'category',
            'price',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Enter resource title'
            }),

            'description': forms.Textarea(attrs={
                'placeholder': 'Describe your resource',
                'rows': 4
            }),

            'price': forms.NumberInput(attrs={
                'placeholder': 'Enter price'
            }),
        }
        