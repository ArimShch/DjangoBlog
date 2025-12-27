from django.urls import path, include

from .views import (
    PostListView, 
    PostDetailView, 
    PostFormCategory, 
    PostCreateView, 
    PostUpdateView, 
    CommentCreateView, 
    PostVyTagListView, 
    RatingCreateView, 
    PostShareEmailView, 
)


urlpatterns = [
    path('post/<int:pk>/comments/create/', CommentCreateView.as_view(), name='comment_create_view'), 
    path('post/share/<slug:slug>', PostShareEmailView.as_view(), name='post_share'), 
    path('post/update/<slug:slug>/', PostUpdateView.as_view(), name='post_update'), 
    path('post/category/<slug:slug>/', PostFormCategory.as_view(), name='post_by_category'), 
    path('post/create/', PostCreateView.as_view(), name='post_create'), 
    path('post/tags/<str:tag>/', PostVyTagListView.as_view(), name='post_by_tags'), 
    path('post/<slug:slug>/',PostDetailView.as_view(), name='post_detail'),
    path('rating/', RatingCreateView.as_view(), name='rating'), 
    path('', PostListView.as_view(), name='home'), 
]


