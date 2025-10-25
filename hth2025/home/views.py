from django.shortcuts import render, redirect
from django.http import HttpResponse
from .forms import RegisterForm
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from home.models import Post, Student, Location

def home_view(response):
    return render(response, "home/home.html", {})

def about_view(response):
    return render(response, "home/about.html", {})

def register_view(response):
    if response.method == "POST":
        form = RegisterForm(response.POST)
        if form.is_valid():
            form.save()
            
    else:
        form = RegisterForm()
    return render(response, "home/register.html", {"form":form})

def create_post_view(request):
    if request.method == 'POST':
        student_id = request.POST.get('student_id')
        location_code = request.POST.get('location_code')
        details = request.POST.get('details', '')

        student = Student.objects.get(id=student_id)
        location = Location.objects.get(code=location_code)

        #check if poster already has an active post
        existing = Post.objects.filter(student=student, status='open', timestamp__gt=timezone.now() - timezone.timedelta(minutes=15))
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

    return render(request, 'home/create_post.html', {})