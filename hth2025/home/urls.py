from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from home.views import get_locations, delete_post, get_user_posts

urlpatterns = [
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('', views.about_view, name='about'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('api/locations/', get_locations, name='get_locations'),
    path('api/posts_by_location/', views.get_posts_by_location, name='get_posts_by_location'),
    path('delete_post/', delete_post, name='delete_post'),
    path('api/user_posts/', get_user_posts, name='get_user_posts'),
]