from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('', views.about_view, name='about'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('api/locations/', views.get_locations, name='get_locations'),
    path('api/posts_by_location/', views.get_posts_by_location, name='get_posts_by_location'),
    path('delete_post/', views.delete_post, name='delete_post'),
    path('api/user_posts/', views.get_user_posts, name='get_user_posts'),
    path('delete_response/', views.delete_response, name='delete_response'),
    path('api/user_responses/', views.get_user_responses, name='get_user_responses'),
    path('api/respond/', views.respond_to_post, name='respond_to_post'),

]