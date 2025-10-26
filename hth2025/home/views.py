from django.shortcuts import render, redirect
from django.http import HttpResponse
from .forms import RegisterForm, LoginForm
from django.utils import timezone
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from home.models import Post, Student, Location
from django.http import JsonResponse
from home.models import Location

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

def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)

            Student.objects.create(
                user=user,
                intials="",
                first_name="",
                last_name="",
                class_year=2026,
                major="",
                gender="",
                profile_photo=None
            )

            return redirect('home')
            
    else:
        form = RegisterForm()
    return render(request, "home/register.html", {"form":form})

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

def get_locations(request):
    locations = Location.objects.all()
    data = [
        {
            'name': loc.name,
            'code': loc.code,
            'lat': loc.latitude,
            'lon': loc.longitude
        }
        for loc in locations if loc.latitude and loc.longitude
    ]
    return JsonResponse({'locations': data})
