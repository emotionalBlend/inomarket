from django import forms
from main.models import Backorder


class BackorderForm(forms.ModelForm):
    class Meta:
        model = Backorder
        fields = ['quantity']
        widgets = {
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
                'value': 1,
            })
        }
        labels = {
            'quantity': 'Нужное количество',
        }
