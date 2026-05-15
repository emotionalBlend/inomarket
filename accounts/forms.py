from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model 

User = get_user_model()  # Получаем кастомную модель пользователя


class CustomRegisterForm(UserCreationForm):
    first_name = forms.CharField(
        label="Имя",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите ваше имя'
        }),
        required=True
    )

    last_name = forms.CharField(
        label="Фамилия",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите вашу фамилию'
        }),
        required=True
    )

    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите ваш email'
        }),
        required=True
    )

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Придумайте пароль'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Повторите пароль'
        })


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'phone', 'address')

        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'id': 'id_first_name'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'id': 'id_last_name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'id': 'id_email'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'id': 'id_phone',
                'placeholder': '+7 (XXX) XXX-XX-XX'
            }),
            'address': forms.TextInput(attrs={
                'class': 'form-control',
                'id': 'id_address',
                'placeholder': 'Улица, дом, квартира'
            }),
        }

