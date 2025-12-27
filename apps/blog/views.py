from django.views.generic import (
    ListView, 
    DetailView, 
    CreateView, 
    UpdateView, 
    View,
)
from django.contrib.auth.mixins import (
    LoginRequiredMixin
)
from django.contrib.postgres.search import (
    SearchQuery, 
    SearchVector, 
    SearchRank, 
)
from django.contrib.messages.views import SuccessMessageMixin
from django.http import HttpResponse, JsonResponse
from django.contrib.auth.models import User
from django.db.models import Count
from django.shortcuts import redirect
from django.utils.formats import date_format
from django.utils.timezone import localtime
from django.shortcuts import render , get_object_or_404
from django.core.mail import send_mail
from django.conf import settings

from taggit.models import Tag

from .models import Post, Category, Rating
from .forms import (
    PostCreateForm, 
    PostUpdateForm, 
    CommentCreateForm, 
    SearchForm, 
    EmailPostForm
)
from ..services.mixins import AuthorRequiredMixin


class PostListView(ListView):
    template_name = 'blog/post_list.html'
    context_object_name = 'posts'
    paginate_by = 4

    def get_queryset(self):
        queryset = Post.post_rat_manager.all()
        search = self.request.GET.get('search')

        if search:
            search_vector = SearchVector('title', weight='A') + \
                            SearchVector('description', weight='B') + \
                            SearchVector('text', weight='C')
            search_query = SearchQuery(search, config='russian')
            queryset = queryset.annotate(
                rank=SearchRank(search_vector, search_query)
            ).filter(rank__gte=0.05).order_by('-rank')
        
        return queryset

    def get_context_data(self, **kwargs):
        context =  super().get_context_data(**kwargs)
        search = self.request.GET.get('search')

        if search:
            context['title'] = f'Поиск: {search}'
        else:
            context['title'] = 'Главная страница'
        
        context['search_form'] = SearchForm(initial={'search': search})
        context['search'] = search

        context['post_user_count'] = User.objects.annotate(post_count=Count('author_posts')).order_by('-post_count')[:5]
        page = context['page_obj']
        context['paginator_range'] = page.paginator.get_elided_page_range(page.number, on_each_side=2, on_ends=0)
        return context


class PostDetailView(DetailView):
    # slug_field = 'slug'
    # slug_url_kwarg = 'slug'
    model = Post
    template_name = 'blog/post_detail.html'
    context_object_name = 'post'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = self.object.title
        context['form'] = CommentCreateForm
        context['comments_count'] = self.object.comments.aggregate(Count('id'))
        return context 


class PostFormCategory(ListView):
    template_name = 'blog/post_list.html'
    context_object_name = 'posts'
    category = None 
    paginate_by = 4

    def get_queryset(self):
        search = self.request.GET.get('search')
        self.category = Category.objects.get(slug=self.kwargs['slug'])
        sub_cat = self.category.get_descendants(include_self=True)
        queryset = Post.post_rat_manager.filter(category__in=sub_cat)

        if search:
            search_vector = SearchVector('title', weight='A') + \
                            SearchVector('description', weight='B') + \
                            SearchVector('text', weight='C')
            search_query = SearchQuery(search, config='russian')
            queryset = queryset.annotate(
                rank=SearchRank(search_vector, search_query)
            ).filter(rank__gte=0.05).order_by('-rank')

        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        search = self.request.GET.get('search')

        if search:
            context['title'] = f'Поиск по категории {self.category.title}: {search}'
        else:
            context['title'] = f'Записи из категории: {self.category.title}'
        
        context['search_form'] = SearchForm(initial={'search': search})
        context['search'] = search

        context['post_user_count'] = User.objects.annotate(post_count=Count('author_posts')).order_by('-post_count')
        context['category'] = self.category
        page = context['page_obj']
        context['paginator_range'] = page.paginator.get_elided_page_range(page.number, on_each_side=2, on_ends=0)
        return context 


class PostVyTagListView(ListView):
    model = Post 
    template_name = 'blog/post_list.html'
    context_object_name = 'posts'
    paginate_by = 10
    tag = None

    def get_queryset(self):
        self.tag = Tag.objects.get(slug=self.kwargs['tag'])
        queryset = Post.objects.filter(tags__slug=self.tag.slug)
        search = self.request.GET.get('search')

        if search:
            search_vector = SearchVector('title', weight='A') + \
                            SearchVector('description', weight='B') + \
                            SearchVector('text', weight='C')
            search_query = SearchQuery(search, config='russian')
            queryset = queryset.annotate(
                rank=SearchRank(search_vector, search_query)
            ).filter(rank__gte=0.05).order_by('-rank')

        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        search = self.request.GET.get('search')

        if search:
            context['title'] = f'Поиск по тегу {self.tag.name}: {search}'
        else:
            context['title'] = f'Статьи по тегу: {self.tag.name}'
        
        context['search_form'] = SearchForm(initial={'search': search})
        context['search'] = search

        context['tag'] = self.tag.name
        return context 


class PostShareEmailView(View):
    def get(self, request, *args, **kwargs):
        slug = self.kwargs['slug']
        post = get_object_or_404(Post, slug=slug, status='published')
        share_form = EmailPostForm(initial={'name': self.request.user.get_full_name(), 
                                            'email_from': self.request.user.email})

        data = {'share_form': share_form, 'post': post, 'status_sent': False}

        return render(request=request, 
                      template_name='blog/post_share.html', 
                      context=data)
    
    def post(self, request, *args, **kwargs):
        slug = self.kwargs['slug']
        post = get_object_or_404(Post, slug=slug, status='published')
        share_form = EmailPostForm(data=request.POST)
        
        if share_form.is_valid():
            clean_dt = share_form.cleaned_data
            article_url = request.build_absolute_uri(post.get_absolute_url())
            subject = f'Пользователь {clean_dt["name"]} рекомендует тебе прочитать статью ' \
                      f'«{post.title}»'
            message = f'Прочитай статью «{post.title}» по ссылке: {article_url}.' \
                      f'\n\n' \
                      f'{clean_dt["name"]} ({clean_dt["email_from"]}) комментирует:\n' \
                      f'> {clean_dt["comment"]}'
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[clean_dt['email_to']]
            )
            sent = True

        share_form = EmailPostForm()
        data = {'share_form': share_form, 'post': post, 'status_sent': sent}

        return render(request=request, 
                        template_name='blog/post_share.html', 
                        context=data)


class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    template_name = 'blog/post_create.html'
    form_class = PostCreateForm
    login_url = 'login'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Создание статьи'
        return context 
    
    def form_valid(self, form):
        form.instance.author = self.request.user 
        return super().form_valid(form)


class PostUpdateView(AuthorRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Post 
    template_name = 'blog/post_update.html'
    context_object_name = 'post'
    form_class = PostUpdateForm
    success_message = 'Статья была успешно обновлена!'
    login_url = 'login'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f'Обновление статьи: { self.object.title }'
        return context
    
    def form_valid(self, form):
        form.instance.updater = self.request.user 
        return super().form_valid(form)
    


class CommentCreateView(LoginRequiredMixin, CreateView):
    form_class = CommentCreateForm

    def is_ajax(self):
        return self.request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    
    def form_invalid(self, form):
        if self.is_ajax():
            return JsonResponse({'error': form.errors}, status=400)
        return super().form_invalid(form)
    
    def form_valid(self, form):
        comment = form.save(commit=False)
        comment.post_id = self.kwargs.get('pk')
        comment.author = self.request.user 
        comment.parent_id = form.cleaned_data.get('parent')
        comment.save()

        if self.is_ajax():
            return JsonResponse({
                'is_child': comment.is_child_node(), 
                'id': comment.id, 
                'author': comment.author.username, 
                'parent_id': comment.parent_id, 
                'time_create': date_format(
                    localtime(comment.time_create), 
                    format='d M Y, H:i', 
                    use_l10n=True, 
                ), 
                'avatar': comment.author.profile.avatar.url, 
                'text': comment.text, 
                'get_absolute_url': comment.author.profile.get_absolute_url()
            }, status=200)
        
        return redirect(comment.post.get_absolute_url())
    
    def handle_no_permission(self):
        return JsonResponse({'error': 'Необходимо авторизоваться для добавления комментариев'}, status=400)
    

class RatingCreateView(View):
    model = Rating

    def post(self, request, *args, **kwargs):
        post_id = request.POST.get('post_id')
        value = int(request.POST.get('value'))
        x_forwarder_for = request.META.get('HTTP_X_FORWARDER_FOR')
        ip = x_forwarder_for.split(',')[0] if x_forwarder_for else request.META.get('REMOTE_ADDR')
        user = request.user 
        
        rating, created = self.model.objects.get_or_create(
            post_id=post_id, 
            user=user, 
            defaults={'value': value, 'ip_address': ip}
        )

        if not created:
            if rating.value == value:
                rating.delete()
            else:
                rating.value = value
                rating.ip_address = ip 
                rating.save()

        return JsonResponse({'rating_sum': rating.post.get_sum_rating()})
    

def tr_handler404(request, exception):
    return render(
        request=request, 
        template_name='errors/error_page.html', 
        status=404, 
        context={
            'title': 'Страница не найдена: 404', 
            'error_message': 'К сожалению такая страница была не найдена или перемещена'
        }
    )

def tr_handler403(request, exception):
    return render(
        request=request, 
        template_name='errors/error_page.html', 
        context={
            'title': 'Ошибка доступа: 403', 
            'error_message': 'Доступ к этой странице ограничен'
        }
    )

def tr_handler500(request):
    return render(
        request=request, 
        template_name='errors/error_page.html', 
        context={
            'title': 'Ошибка серввера: 500', 
            'error_message': 'Внутренняя ошибка сайта, вернитесь на главную страницу, отчет об ошибке мы направим администрации сайта', 
        }
    )

