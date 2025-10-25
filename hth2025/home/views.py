from django.shortcuts import render
from django.http import HttpResponse
from .forms import RegisterForm

# Create your views here.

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