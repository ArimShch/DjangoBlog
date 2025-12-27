from django.db import models
from django.core.validators import FileExtensionValidator
from django.contrib.auth.models import User
from django.urls import reverse
from django.db.models import Count, Sum

from mptt.models import MPTTModel, TreeForeignKey
from taggit.managers import TaggableManager

from ..services.utils import unique_slugify


class Category(MPTTModel):
    title = models.CharField(max_length=255, verbose_name='Название категории')
    slug = models.SlugField(max_length=255, blank=True, verbose_name='URL категории')
    description = models.TextField(max_length=300, verbose_name='Описание категории')
    parent = TreeForeignKey(
        'self', 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True, 
        db_index=True, 
        related_name='children', 
        verbose_name='Родительская категория', 
    )

    class MPTTMeta:
        order_insertion_by = ('title', )
        # Сортировка по вложенности

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        db_table = 'app_categories'

    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return reverse('post_by_category', kwargs={'slug': self.slug})


class PostPublishedManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(status='published')

class PostRatingManager(PostPublishedManager):
    def get_queryset(self):
        return super().get_queryset().annotate(
            sum_likes=Sum('ratings__value')
        ).select_related(
            'author', 'category'
        ).order_by('-create')

class Post(models.Model):
    objects = models.Manager()
    published = PostPublishedManager()
    post_rat_manager = PostRatingManager()

    STATUS_OPTIONS = (
        ('published', 'Опубликовано'),
        ('draft', 'Черновик')
    )

    title = models.CharField(max_length=255, verbose_name='Название статьи')
    slug = models.SlugField(max_length=255, blank=True, unique=True, verbose_name='URL')
    description = models.TextField(max_length=500, verbose_name='Краткое описание')
    text = models.TextField(verbose_name='Полный текст')
    category = TreeForeignKey(to='Category', on_delete=models.PROTECT, 
                              related_name='posts', verbose_name='Категория')
    thumbnail = models.ImageField(
        blank=True, 
        upload_to='images/thumbnails/%Y/%m/%d/%H/', 
        validators=[FileExtensionValidator(allowed_extensions=('png', 'jpg', 'webp', 'jpeg'))],
        verbose_name='Изображение поста'
    )
    status = models.CharField(
        choices=STATUS_OPTIONS, 
        default='published', 
        verbose_name='Статус записи', 
        max_length=10, 
    )
    create = models.DateTimeField(auto_now_add=True, verbose_name='Время добавления')
    update = models.DateTimeField(auto_now=True, verbose_name='Время обновления')
    author = models.ForeignKey(
        to=User,
        on_delete=models.SET_DEFAULT, 
        related_name='author_posts',
        default=1,
        verbose_name='Автор'
    )
    updater = models.ForeignKey(
        to=User, 
        on_delete=models.SET_NULL, 
        null=True,
        related_name='updater_posts', 
        blank=True,
        verbose_name='Обновил'
    )
    fixed = models.BooleanField(default=False,
                                verbose_name='Прикреплено')
    tags = TaggableManager()

    class Meta:
        db_table = 'blog_post'
        ordering = ['-fixed', '-create']
        indexes = [models.Index(fields=['-fixed', '-create', 'status'])]
        verbose_name = 'Пост'
        verbose_name_plural = 'Посты'

    def get_sum_rating(self):
        return sum([rat.value for rat in self.ratings.all()])

    def __str__(self):
        return f'{self.create} | {self.title}'
    
    def get_absolute_url(self):
        return reverse('post_detail', kwargs={'slug': self.slug})

    def save(self, *args, **kwargs):
        self.slug = unique_slugify(self, self.title, self.slug)
        super().save(*args, **kwargs)


class CommentManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().select_related(
            'author', 
            'author__profile'
        ).order_by('time_create')

class Comment(MPTTModel):
    # objects = models.Manager()
    objects = CommentManager()

    post = models.ForeignKey(Post, on_delete=models.CASCADE, verbose_name='Запись',
                             related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Автор комментария', 
                               related_name='author_comments')
    text = models.TextField(verbose_name='Текст комментария', max_length=3000)
    time_create = models.DateTimeField(verbose_name='Время добавления', auto_now_add=True)
    time_update = models.DateTimeField(verbose_name='Время обновления', auto_now=True)
    parent = TreeForeignKey(
        'self', 
        verbose_name='Родительский комментарий', 
        null=True, 
        blank=True, 
        related_name='children', 
        on_delete=models.CASCADE, 
    )

    class MPTTMeta:
        order_insertion_by = ('time_create', )

    class Meta:
        ordering = ['time_create', ]
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'

    def __str__(self):
        return f'{self.author} - {self.text}'
    

class Rating(models.Model):
    objects = models.Manager()

    post = models.ForeignKey(to=Post, verbose_name='Запись', on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(to=User, verbose_name='Пользователь', on_delete=models.CASCADE, blank=True, null=False)
    value = models.IntegerField(
        verbose_name='Значение',
        choices=[(1, 'Нравится'), 
                 (-1, 'Не нравится')] 
    )
    time_create = models.DateTimeField(verbose_name='Время добавления', auto_now_add=True)
    ip_address = models.GenericIPAddressField(verbose_name='IP Адрес')

    class Meta:
        unique_together = ('post', 'user')
        ordering = ('time_create', )
        indexes = [models.Index(fields=['-time_create', 'value'])]
        verbose_name = 'Рейтинг'
        verbose_name_plural = 'Рейтинги'

    def __str__(self):
        return f'{self.user} - {self.value} - {self.post.title}'









