from django.contrib.sitemaps import Sitemap

from .models import Post, Category


class PostSitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0.8

    def items(self):
        return Post.published.all()
    
    def lastmode(self, obj):
        return obj.update 

class CategorySitemap(Sitemap):
    changefreq = 'monthly'
    priority = 0.5

    def items(self):
        return Category.objects.all()

    def location(self, obj):
        return obj.get_absolute_url()
    
     