from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import path, include
from django.conf.urls.static import static
from django.conf import settings

from debug_toolbar.toolbar import debug_toolbar_urls

from apps.blog.feeds import LatestPostFeed
from apps.blog.sitemaps import PostSitemap, CategorySitemap

sitemaps = {
    'posts': PostSitemap, 
    'catehgories': CategorySitemap, 
}

handler403 = 'apps.blog.views.tr_handler403'
handler404 = 'apps.blog.views.tr_handler404'
handler500 = 'apps.blog.views.tr_handler500'

urlpatterns = [
    path('oauth/', include('social_django.urls', namespace='social')), 
    path('ckeditor/', include('ckeditor_uploader.urls')), 
    path('admin/', admin.site.urls),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'), 
    path('feeds/latest/', LatestPostFeed(), name='latest_post_feed'),
    path('', include('apps.blog.urls')), 
    path('', include('apps.accounts.urls')),
    path('', include('django.contrib.auth.urls')),  
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += debug_toolbar_urls()

    
