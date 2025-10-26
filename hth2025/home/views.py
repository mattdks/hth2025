from django.shortcuts import render, redirect
from django.http import HttpResponse
from .forms import RegisterForm, LoginForm, UserInfoForm
from django.utils import timezone
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, api_view, permission_classes
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from home.models import Post, Student, Location
from django.http import JsonResponse
from home.models import Location

@login_required
def dashboard_view(response):
    return render(response, "home/dashboard.html", {})

def about_view(response):
    return render(response, "home/about.html", {})

def login_view(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            login(request, form.user)
            return redirect('dashboard')
    else:
        form = LoginForm()
    return render(request, "home/login.html", {"form": form})

def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            email = form.cleaned_data['email']
            if User.objects.filter(email=email).exists():
                raise ValidationError("An account with this email already exists.")
            base_username = email.split('@')[0]
            counter = 1
            username = base_username
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1
            
            user.username = username
            user.save()

            login(request, user)

            Student.objects.create(
                user=user,
                initials="",
                first_name="",
                last_name="",
                class_year="",
                major="",
                gender="",
                profile_photo=None
            )

            return redirect('home')
            
    else:
        form = RegisterForm()
    return render(request, "home/register.html", {"form":form})

@login_required
def profile_view(request):
    student = Student.objects.get(user=request.user)
    print("Request method:", request.method)

    if request.method == "POST":
        form = UserInfoForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            print("Hello")
            form.save()
            print("Saved initials:", student.initials)
            student.refresh_from_db()
            print("Reloaded initials:", student.initials)
            return redirect('profile')
        else:
            print("Form errors:", form.errors)
    else:
        
        form = UserInfoForm(instance=student)

    return render(request, "home/profile.html", {"student": student, "form": form})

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

@login_required
def get_posts_by_location(request):
    code = request.GET.get('location_code')
    print("get_posts_by_location called with code:", code)
    try:
        location = Location.objects.get(code=code)
    except Location.DoesNotExist:
        return JsonResponse({'error': 'Location not found'}, status=404)

    cutoff = timezone.now() - timezone.timedelta(minutes=15)
    posts = Post.objects.filter(location=location, status='open', timestamp__gt=cutoff)

    data = {
        'location_name': location.name,
        'posts': [{
            'student_initials': post.student.initials,
            'class_year': post.student.class_year,
            'major': post.student.major,
            'details': post.details,
            'timestamp': post.timestamp.strftime('%Y-%m-%d %H:%M'),
        } for post in posts]
    }
    print("")
    
    print("Active posts at location:", data['posts'])
    return JsonResponse(data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def respond_to_post(request):
    post_id = request.data.get('post_id')
    post = get_object_or_404(Post, id=post_id)

    #prevent responding to your own post
    if post.user == request.user:
        return Response({"error": "You cannot respond to your own post."}, status=400)

    response = Response.objects.create(
        post=post,
        user=request.user,
        message="Interested!"  # or whatever you want to capture
    )
    return Response({"success": True, "response_id": response.id})

