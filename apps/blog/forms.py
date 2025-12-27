from django import forms
from django.contrib.auth.models import User

from taggit.forms import TagWidget, TagField
from ckeditor.fields import CKEditorWidget

from .models import Post, Category, Comment


class SearchForm(forms.Form):
    search = forms.CharField(
        required=False, 
        widget=forms.TextInput(
            attrs={
                'class': 'search-field', 
                'placeholder': 'Поиск...'
            }, 
        )
    )

class PostCreateForm(forms.ModelForm):
    title = forms.CharField(
        label='Введите название статьи', 
        max_length=255, 
        widget=forms.TextInput(
            attrs={'class': 'form-field', 
                   'placeholder': 'Название поста'}
        )
    )
    category = forms.ModelChoiceField(
        label='Категория', 
        queryset=Category.objects.all(),  
        widget=forms.Select(
            attrs={'class': 'form-field form-select'},
        )
    )
    description = forms.CharField(
        label='Краткое описание', 
        max_length=500, 
        # widget=forms.Textarea(
        #     attrs={'class': 'form-field textarea-desc', 
        #            'placeholder': 'Краткое описание'}
        # )
        widget=CKEditorWidget(
            config_name='description_ckeditor'
        )
    )
    text = forms.CharField(
        label='Текст статьи', 
        # widget=forms.Textarea(
        #     attrs={'class': 'form-field textarea-text', 
        #            'placeholder': 'Текст'}, 
        # )
        widget=CKEditorWidget(
            config_name='text_ckeditor', 
        )
    )
    tags = TagField(
        label='Введите теги через запятую', 
        required=False, 
        widget=TagWidget(attrs={
            'class': 'form-field', 
            'placeholder': 'Теги'
        })
    )
    thumbnail = forms.ImageField(
        label='Обложка статьи', 
        widget=forms.FileInput(
            attrs={'class': 'form-field form-file'}
        )
    )
    status = forms.CharField(
        label='Статус публикации', 
        max_length=10, 
        widget=forms.Select(
            attrs={'class': 'form-field form-select'}, 
            choices=Post.STATUS_OPTIONS
        )
    )

    class Meta:
        model = Post 
        fields = ('title', 'category', 'description', 
                  'text', 'thumbnail', 'status', 'tags')


class PostUpdateForm(forms.ModelForm):
    title = forms.CharField(
        label='Введите название статьи', 
        max_length=255, 
        widget=forms.TextInput(
            attrs={'class': 'form-field', 
                   'placeholder': 'Название поста'}
        )
    )
    category = forms.ModelChoiceField(
        label='Категория', 
        queryset=Category.objects.all(),  
        widget=forms.Select(
            attrs={'class': 'form-field form-select'},
        )
    )
    description = forms.CharField(
        label='Краткое описание', 
        max_length=500, 
        # widget=forms.Textarea(
        #     attrs={'class': 'form-field textarea-desc', 
        #            'placeholder': 'Краткое описание'}
        # )
        widget=CKEditorWidget(
            config_name='description_ckeditor'
        )
    )
    text = forms.CharField(
        label='Текст статьи', 
        # widget=forms.Textarea(
        #     attrs={'class': 'form-field textarea-text', 
        #            'placeholder': 'Текст'}, 
        # )
        widget=CKEditorWidget(
            config_name='text_ckeditor'
        )
    )
    tags = TagField(
        label='Введите теги через запятую', 
        required=False, 
        widget=TagWidget(attrs={
            'class': 'form-field', 
            'placeholder': 'Теги'
        })
    )
    thumbnail = forms.ImageField(
        label='Обложка статьи', 
        widget=forms.FileInput(
            attrs={'class': 'form-field form-file'}
        )
    )
    status = forms.CharField(
        label='Статус публикации', 
        max_length=10, 
        widget=forms.Select(
            attrs={'class': 'form-field form-select'}, 
            choices=Post.STATUS_OPTIONS
        )
    )
    fixed = forms.BooleanField(
        label='Закрепить', 
        required=False,
        widget=forms.CheckboxInput(
            attrs={'class': 'form-field form-checkbox'} 
        )
    )

    class Meta:
        model = Post 
        fields = ('title', 'category', 'description', 
                  'text', 'thumbnail', 'status', 'fixed', 'tags')


class CommentCreateForm(forms.ModelForm):
    parent = forms.IntegerField(
        widget=forms.HiddenInput, 
        required=False
    )
    text = forms.CharField(
        label='', 
        widget=forms.Textarea(
            attrs={'class': 'comment-field area', 
                   'placeholder': 'Комментарий'}
        )
    )

    class Meta:
        model = Comment
        fields = ('text', )


class EmailPostForm(forms.Form):
    name = forms.CharField(
        label='Ваше имя',
        max_length=25,
        required=True,
        error_messages={
            'required': '*Пожалуйста, заполните это поле!',
            'max_length': '*Максимальная длина имени - 25 символов.'
        },
        widget=forms.TextInput(attrs={'class': 'form-field', 'placeholder': 'Имя'})
    )
    email_from = forms.EmailField(
        label='Ваш E-mail адрес',
        required=True,
        error_messages={
            'required': '*Пожалуйста, заполните это поле!',
            'invalid': '*Введите корректно Email-адрес!',
        },
        widget=forms.EmailInput(attrs={'class': 'form-field', 'placeholder': 'Ваш E-mail'})
    )
    email_to = forms.EmailField(
        label='E-mail адрсе получателя',
        required=True,
        error_messages={
            'required': '*Пожалуйста, заполните это поле!',
            'invalid': '*Введите корректно Email-адрес!',
        },
        widget=forms.EmailInput(attrs={'class': 'form-field', 'placeholder': 'E-mail получателя'})
    )
    comment = forms.CharField(
        label='Комментарий к письму',
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-field form-field--comment',
                                     'placeholder': 'Ваш комментарий...'})
    )
