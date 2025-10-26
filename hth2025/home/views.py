from django.shortcuts import render, redirect
from django.http import HttpResponse
from .forms import RegisterForm, LoginForm
from django.utils import timezone
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from home.models import Post, Student, Location

def home_view(response):
    return render(response, "home/home.html", {})

def about_view(response):
    return render(response, "home/about.html", {})

def login_view(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            login(request, form.user)
            return redirect('home')
    else:
        form = LoginForm()
    return render(request, "home/login.html", {"form": form})

def register_view(response):
    if response.method == "POST":
        form = RegisterForm(response.POST)
        if form.is_valid():
            form.save()
            
    else:
        form = RegisterForm()
    return render(response, "home/register.html", {"form":form})

@login_required
def create_post_view(request):
    if request.method == 'POST':
        location_code = request.POST.get('location_code')
        details = request.POST.get('details', '')

        student = Student.objects.get(user=request.user)
        location = Location.objects.get(code=location_code)

        #check if poster already has an active post
        existing = Post.objects.filter(
            student=student,
            status='open',
            timestamp__gt=timezone.now() - timezone.timedelta(minutes=15)
        )
        if existing.exists():
            return render(request, 'error.html', {'message': 'You already have an active post!'})

        Post.objects.create(
            student=student,
            location=location,
            details=details,
            status='open',
            timestamp=timezone.now()
        )
        return redirect('home')
    
    locations = Location.objects.all()
    return render(request, 'home/create_post.html', {'locations': locations})

