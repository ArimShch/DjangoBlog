from django.views.generic import (
    DetailView, 
    UpdateView, 
    CreateView
)
from django.contrib.auth.views import LoginView, LogoutView
from django.db import transaction
from django.urls import reverse_lazy

from django.contrib.messages.views import SuccessMessageMixin
from .models import Profile 
from .forms import (
    UserUpdateForm, 
    ProfileUpdateForm, 
    UserRegisterForm, 
    UserLoginForm, 
)


class ProfileDetailView(DetailView):
    model = Profile
    template_name = 'accounts/profile_detail.html'
    context_object_name = 'profile'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Профиль: {self.object.user.username}'
        context['user_posts'] = self.object.user.author_posts.all()
        return context 
    

class ProfileUpdateView(UpdateView):
    model = Profile 
    form_class = ProfileUpdateForm
    template_name = 'accounts/profile_edit.html'

    def get_object(self, queryset=None):
        return self.request.user.profile
    
    def get_context_data(self, **kwargs):
        context =  super().get_context_data(**kwargs)
        context['title'] = f'Редактирование профиля'

        if self.request.POST:
            context['user_form'] = UserUpdateForm(self.request.POST, 
                                                  instance=self.request.user)
        else:
            context['user_form'] = UserUpdateForm(instance=self.request.user) 
        
        return context 
    
    def form_valid(self, form):
        context = self.get_context_data()
        user_form = context['user_form']
        with transaction.atomic():
            if all([form.is_valid(), user_form.is_valid()]):
                user_form.save()
                form.save()
            else:
                return self.render_to_response(context)
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('profile_detail', kwargs={'slug': self.object.slug})


class UserRegisterView(SuccessMessageMixin, CreateView):
    form_class = UserRegisterForm
    template_name = 'accounts/user_register.html'
    success_url = reverse_lazy('home')
    success_message = 'Вы успешно зарегистрировались. Можейте войти в систему!'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Регистрация'
        return context
    

class UserLoginView(SuccessMessageMixin, LoginView):
    form_class = UserLoginForm
    template_name = 'accounts/user_login.html'
    next_page = 'home'
    success_message = 'Добро пожаловать на сайт!'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Авторизация на сайте'
        return context 
    

class UserLogoutView(LogoutView):
    next_page = 'home'


