
from django import forms
from .models import Clothing


class ClothingForm(forms.ModelForm):

    class Meta:
        model = Clothing
        fields = ['image', 'category', 'color']

        widgets = {
            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),
            'category': forms.Select(
                choices=[
                    ('Shirt', 'Shirt'),
                    ('T-Shirt', 'T-Shirt'),
                    ('Jeans', 'Jeans'),
                    ('Trousers', 'Trousers'),
                    ('Kurti', 'Kurti'),
                    ('Dress', 'Dress'),
                    ('Saree', 'Saree'),
                    ('Jacket', 'Jacket'),
                    ('Other', 'Other'),
                ],
                attrs={'class': 'form-control'}
            ),
            'color': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter clothing color'
            }),
        }
