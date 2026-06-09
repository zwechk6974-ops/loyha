from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import CustomUser


class AdminLoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Login',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Loginni kiriting',
            'autocomplete': 'username'
        })
    )
    password = forms.CharField(
        label='Parol',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Parolni kiriting',
            'autocomplete': 'current-password',
            'id': 'password-input'
        })
    )


class UserLoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Login',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Loginni kiriting',
            'autocomplete': 'username'
        })
    )
    password = forms.CharField(
        label='Parol',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Parolni kiriting',
            'autocomplete': 'current-password',
            'id': 'password-input'
        })
    )


class UserCreationForm(forms.ModelForm):
    password1 = forms.CharField(
        label='Parol',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Parolni kiriting',
            'id': 'new-password'
        })
    )
    password2 = forms.CharField(
        label='Parolni tasdiqlang',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Parolni qayta kiriting',
            'id': 'confirm-password'
        })
    )
    phone_numbers = forms.CharField(
        label='Telefon raqamlar',
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+998901234567, +998987654321'
        })
    )

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'username']
        labels = {
            'first_name': 'Ism',
            'last_name': 'Familiya',
            'username': 'Login',
        }
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ismni kiriting'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Familiyani kiriting'}),
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Loginni kiriting'}),
        }

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Parollar bir xil emas!")
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        user.user_type = 'user'
        user.phone_numbers = self.cleaned_data.get('phone_numbers', '')
        if commit:
            user.save()
        return user


class UserEditForm(forms.ModelForm):
    phone_numbers = forms.CharField(
        label='Telefon raqamlar',
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+998901234567, +998987654321'})
    )

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'username', 'phone_numbers']
        labels = {
            'first_name': 'Ism',
            'last_name': 'Familiya',
            'username': 'Login',
        }
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'username': forms.TextInput(attrs={'class': 'form-control'}),
        }


class PasswordChangeForm(forms.Form):
    new_password = forms.CharField(
        label='Yangi parol',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Yangi parolni kiriting'
        })
    )
    confirm_password = forms.CharField(
        label='Parolni tasdiqlang',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Parolni qayta kiriting'
        })
    )

    def clean(self):
        cleaned_data = super().clean()
        new_pass = cleaned_data.get('new_password')
        confirm = cleaned_data.get('confirm_password')
        if new_pass and confirm and new_pass != confirm:
            raise forms.ValidationError("Parollar bir xil emas!")
        return cleaned_data
