from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm

from django_recaptcha.fields import ReCaptchaField

from .models import Profile 


class UserUpdateForm(forms.ModelForm):
    username = forms.CharField(
        max_length=100, 
        widget=forms.TextInput(attrs={'class': 'form-field', 
                                      'placeholder': 'Введите username'})    
    )
    email = forms.EmailField(
        widget=forms.TextInput(attrs={'class': 'form-field', 
                                      'placeholder': 'Введите E-mail'})
    )
    first_name = forms.CharField(
        max_length=100, 
        widget=forms.TextInput(attrs={'class': 'form-field', 
                                      'placeholder': 'Введите имя'})
    )
    last_name = forms.CharField(
        max_length=100, 
        widget=forms.TextInput(attrs={'class': 'form-field', 
                                      'placeholder': 'Введите фамилию'})
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name')

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email and User.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('E-mail адрес должен быть уникальным!')
        return email
    

class ProfileUpdateForm(forms.ModelForm):
    birth_date = forms.DateField(
        widget=forms.TextInput(attrs={'class': 'form-field', 
                                      'placeholder': 'Введите дату рождения'})
    )
    bio = forms.CharField(
        max_length=500, 
        widget=forms.Textarea(attrs={'class': 'form-field field-area', 
                                      'placeholder': 'Введите информацию о себе'})
    )
    avatar = forms.ImageField(
        widget=forms.FileInput(attrs={'class': 'form-field field-avatar', 
                                      })
    )

    class Meta:
        model = Profile 
        fields = ('birth_date', 'bio', 'avatar')


class UserRegisterForm(UserCreationForm):
    first_name = forms.CharField(
        label='Введите имя',
        max_length=100, 
        required=True, 
        error_messages={
            'required': 'Пожалуйста, заполните это поле!', 
            'max_length': 'Введите имя до 100 символов!', 
            'invalid': 'Введите корректное имя!',
        },
        widget=forms.TextInput(
            attrs={'class': 'form-field', 
                   'placeholder': 'Имя'}
        )
    )
    last_name = forms.CharField(
        label='Введите фамилию',
        max_length=100, 
        required=False, 
        error_messages={
            'max_length': 'Введите фамилию до 100 символов!', 
            'invalid': 'Введите корректное имя!',
        }, 
        widget=forms.TextInput(
            attrs={'class': 'form-field', 
                   'placeholder': 'Фамилия'}
        )
    )
    username = forms.CharField(
        label='Введите имя пользователя',
        max_length=30, 
        required=True, 
        error_messages={
            'required': 'Пожалуйста, заполните это поле!', 
            'max_length': 'Введите username до 30 символов!',
            'invalid': 'Введите корректно username!',
        }, 
        widget=forms.TextInput(
            attrs={'class': 'form-field', 
                   'placeholder': 'Username'}
        )
    )
    email = forms.EmailField(
        label='Введите E-mail адрес', 
        required=True, 
        error_messages={
            'required': 'Пожалуйста, заполните это поле!', 
            'invalid': 'Введите корректно Email-адрес!'
        }, 
        widget=forms.EmailInput(
            attrs={'class': 'form-field', 
                   'placeholder': 'E-mail'}
        )
    )
    password1 = forms.CharField(
        label='Введите пароль', 
        required=True, 
        error_messages={
            'required': 'Пожалуйста, заполните это поле!', 
            'invalid': 'Введите корректно пароль!'
        }, 
        widget=forms.PasswordInput(
            attrs={'class': 'form-field', 
                   'placeholder': 'Пароль'}
        )
    )
    password2 = forms.CharField(
        label='Повторите пароль', 
        required=True, 
        error_messages={
            'required': 'Пожалуйста, заполните это поле!', 
            'invalid': 'Введите корректно пароль!'
        }, 
        widget=forms.PasswordInput(
            attrs={'class': 'form-field', 
                   'placeholder': 'Пароль'}
        )
    )
    
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'username', 'email', 
                  'password1', 'password2')
        
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email and User.objects.filter(email=email).exists():
            raise forms.ValidationError('Такой E-mail уже используется в системе!')
        return email
    

class UserLoginForm(AuthenticationForm):
    username = forms.CharField(
        label='Введите ваше имя пользователя',
        max_length=30, 
        required=True, 
        error_messages={
            'required': 'Пожалуйста, заполните это поле!', 
            'max_length': 'Введите username до 30 символов!',
            'invalid': 'Введите корректно username!',
        }, 
        widget=forms.TextInput(
            attrs={'class': 'form-field', 
                   'placeholder': 'Username'}
        )
    )
    password = forms.CharField(
        label='Введите пароль', 
        required=True, 
        error_messages={
            'required': 'Пожалуйста, заполните это поле!', 
            'invalid': 'Введите корректно пароль!'
        }, 
        widget=forms.PasswordInput(
            attrs={'class': 'form-field', 
                   'placeholder': 'Пароль'}
        )
    )
    recaptcha = ReCaptchaField(
        label='', 
    )


    class Meta:
        model = User
        fields = ['username', 'password', 'recaptcha']





