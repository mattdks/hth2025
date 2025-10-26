from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('about/', views.about_view, name='about'),
    path('register/', views.register_view, name='register'),
    path('create_post/', views.create_post_view, name='create'),
    path('login/', auth_views.LoginView.as_view(template_name='home/login.html'), name='login'),
]

