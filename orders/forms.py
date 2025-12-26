from django import forms
from main.models import Order

class OrderCreateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = [
            'first_name', 
            'last_name', 
            'email', 
            'phone', 
            'address',
            'delivery_method',
            'payment_method',
            'comment'
        ]
        widgets = {
            'delivery_method': forms.RadioSelect(attrs={'class': 'form-check-input'}),
            'payment_method': forms.RadioSelect(attrs={'class': 'form-check-input'}),
            'comment': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Добавляем классы form-control для всех полей
        for field in self.fields:
            if field not in ['delivery_method', 'payment_method']:
                self.fields[field].widget.attrs.update({'class': 'form-control'})
        
        # Настраиваем placeholder'ы
        self.fields['first_name'].widget.attrs['placeholder'] = 'Введите ваше имя'
        self.fields['last_name'].widget.attrs['placeholder'] = 'Введите вашу фамилию'
        self.fields['email'].widget.attrs['placeholder'] = 'example@example.com'
        self.fields['phone'].widget.attrs['placeholder'] = '+7 (XXX) XXX-XX-XX'
        self.fields['address'].widget.attrs['placeholder'] = 'Улица, дом, квартира'
        self.fields['comment'].widget.attrs['placeholder'] = 'Ваши пожелания к заказу'

        # Настраиваем labels
        self.fields['first_name'].label = 'Имя'
        self.fields['last_name'].label = 'Фамилия'
        self.fields['email'].label = 'Email'
        self.fields['phone'].label = 'Номер телефона'
        self.fields['address'].label = 'Адрес доставки'
        self.fields['delivery_method'].label = 'Способ доставки'
        self.fields['payment_method'].label = 'Способ оплаты'
        self.fields['comment'].label = 'Комментарий к заказу'