from django.shortcuts import render
from django.http import HttpResponse

# Create your views here.

def home_view(response):
    return render(response, "home/home.html", {})

def about_view(response):
    return render(response, "home/about.html", {})