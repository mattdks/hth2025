from django.shortcuts import render, redirect
from django.http import HttpResponse
from .forms import RegisterForm, LoginForm, UserInfoForm, PostForm
from django.utils import timezone
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.views.decorators.http import require_POST
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from home.models import Post, Student, Location, Response, ConfirmedMatch
from django.http import JsonResponse
from home.models import Location
from django.core.serializers import serialize

import json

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
            )

            return redirect('profile')
            
    else:
        form = RegisterForm()
    return render(request, "home/register.html", {"form":form})

@login_required
def profile_view(request):
    student = Student.objects.get(user=request.user)
    
    if request.method == "POST":
        form = UserInfoForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            student.refresh_from_db()
            return redirect('profile')
    else:
        
        form = UserInfoForm(instance=student)

    return render(request, "home/profile.html", {"student": student, "form": form})

@login_required
def dashboard_view(request):
    student = Student.objects.get(user=request.user)
    user_posts = Post.objects.filter(
        student=student,
        status='open',
        timestamp__gt=timezone.now() - timezone.timedelta(minutes=15)
    )
    user_responses = Response.objects.filter(responder=student)

    user_posts_data = [
        {
            'id': post.id,
            'student_initials': post.student.initials,
            'class_year': post.student.class_year,
            'major': post.student.major,
            'details': post.details,
            'timestamp': post.timestamp.isoformat()
        }
        for post in user_posts
    ]

    user_responses_data = [
    {
        'id': resp.id,
        # show the poster's initials (the post the user responded to), not the responder's own initials
        'student_initials': resp.post.student.initials,
        'class_year': resp.post.student.class_year,
        'major': resp.post.student.major,
        # don't expose full post details to others in lists; this matches the API used by refresh
        'details': resp.post.details,
        'timestamp': resp.timestamp.isoformat()
    }
    for resp in user_responses
]

    if request.method == 'POST':
        form = PostForm(request.POST, student=student)
        if form.is_valid():
            location = Location.objects.get(code=form.cleaned_data['location_code'])

            existing = Post.objects.filter(
                student=student,
                status='open',
                timestamp__gt=timezone.now() - timezone.timedelta(minutes=15)
            )
            if existing.exists():
                return JsonResponse({'error': 'Only one active post is allowed'}, status=400)

            Post.objects.create(
                student=student,
                location=location,
                details=form.cleaned_data['details'],
                status='open',
                timestamp=timezone.now()
            )
            return redirect('dashboard')
    else:
        form = PostForm(student=student)

    return render(request, 'home/dashboard.html', {
        'post_form': form,
        'student': student,
        'user_posts_json': json.dumps(user_posts_data),
        'user_responses_json': json.dumps(user_responses_data)
    })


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
            'id': post.id,  # ✅ Add this line
            'student_initials': post.student.initials,
            'class_year': post.student.class_year,
            'major': post.student.major,
            # Do not expose full details to other users until a poster confirms the match
            'details_hidden': True,
            'timestamp': post.timestamp.strftime('%Y-%m-%d %H:%M'),
            'is_own_post': post.student.user == request.user  # optional, for button logic
        } for post in posts]
    }

    print("Active posts at location:", data['posts'])
    return JsonResponse(data)

@require_POST
@login_required
def respond_to_post(request):
    try:
        data = json.loads(request.body)
        post_id = data.get('post_id')
        print("Received post_id:", post_id)

        if post_id is None:
            return JsonResponse({'error': 'Missing post_id'}, status=400)

        post = Post.objects.get(id=post_id)

        if post.student.user == request.user:
            return JsonResponse({'error': 'Cannot respond to your own post'}, status=400)

        existing = Response.objects.filter(responder=request.user.student, status='pending')
        if existing.exists():
            return JsonResponse({'error': 'You already have an active response'}, status=400)

        student = Student.objects.get(user=request.user)
        response = Response.objects.create(
            post=post,
            responder=student,
            status='pending'
        )
        return JsonResponse({'success': True, 'response_id': response.id})
    except Post.DoesNotExist:
        return JsonResponse({'error': 'Post not found'}, status=404)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JsonResponse({'error': str(e)}, status=500)

@require_POST
@login_required
def delete_post(request):
    try:
        data = json.loads(request.body)
        post_id = data.get('post_id')
        post = Post.objects.get(id=post_id, student=request.user.student)
        post.status = 'closed'  # or post.delete() if you prefer hard delete
        post.save()
        return JsonResponse({'success': True})
    except Post.DoesNotExist:
        return JsonResponse({'error': 'Post not found or already deleted.'}, status=404)
    
@login_required
def get_user_posts(request):
    student = Student.objects.get(user=request.user)
    posts = Post.objects.filter(student=student, status='open', timestamp__gt=timezone.now() - timezone.timedelta(minutes=15))

    data = [
        {
            'id': post.id,
            'student_initials': post.student.initials,
            'class_year': post.student.class_year,
            'major': post.student.major,
            'details': post.details,
            'timestamp': post.timestamp.isoformat()
        }
        for post in posts
    ]
    return JsonResponse({'posts': data})

@require_POST
@login_required
def delete_response(request):
    try:
        data = json.loads(request.body)
        response_id = data.get('response_id')
        response = Response.objects.get(id=response_id, responder=request.user.student)
        response.delete()
        return JsonResponse({'success': True})
    except Response.DoesNotExist:
        return JsonResponse({'error': 'Response not found or already deleted.'}, status=404)

@login_required
def get_responses_to_user_posts(request):
    student = Student.objects.get(user=request.user)
    responses = Response.objects.filter(post__student=student, status='pending')

    data = [
        {
            'id': response.id,
            'responder_initials': response.responder.initials,
            'responder_major': response.responder.major,
            'responder_class_year': response.responder.class_year,
            'post_details': response.post.details,
            'timestamp': response.timestamp.isoformat()
        }
        for response in responses
    ]
    return JsonResponse({'responses': data})

def full_name(user):
    name = user.get_full_name()
    if name:
        return name
    #fallbacks
    if user.first_name or user.last_name:
        return f"{(user.first_name or '').strip()} {(user.last_name or '').strip()}".strip()
    return user.username

@require_POST
@login_required
def cancel_response(request):
    data = json.loads(request.body)
    response_id = data.get('response_id')
    response = Response.objects.get(id=response_id, post__student=request.user.student)
    response.status = 'cancelled'
    response.save()
    return JsonResponse({'success': True})

@login_required
def get_user_responses(request):
    student = Student.objects.get(user=request.user)
    responses = Response.objects.filter(responder=student)

    data = [
        {
            'id': response.id,
            'student_initials': response.post.student.initials,
            'class_year': response.post.student.class_year,
            'major': response.post.student.major,
            # Only reveal full post details to the responder after the poster confirms the match
            'details': (response.post_details_cached if response.status == 'confirmed' else ''),
            'details_hidden': (response.status != 'confirmed'),
            'timestamp': response.timestamp.isoformat()
        }
        for response in responses
    ]
    return JsonResponse({'responses': data})

@login_required
def get_incoming_response(request):
    student = Student.objects.get(user=request.user)
    response = Response.objects.filter(post__student=student, status='pending').first()

    if not response:
        return JsonResponse({'response': None})

    data = {
        'response_id': response.id,
        'responder_initials': response.responder.initials,
        'responder_fullname': f"{response.responder.first_name} {response.responder.last_name}".strip(),
        'post_details': response.post.details,
        'post_id': response.post.id,
        'timestamp': response.timestamp.isoformat()
    }
    return JsonResponse({'response': data})

@require_POST
@login_required
def confirm_response(request):
    data = json.loads(request.body)
    response_id = data.get('response_id')
    response = Response.objects.select_related('responder__user', 'post__student__user') \
        .get(id=response_id, post__student=request.user.student)

    responder_name = full_name(response.responder.user)
    post_details = response.post.details

    # Create a one-time ConfirmedMatch for the responder so we can delete the Post/Response
    ConfirmedMatch.objects.create(
        responder=response.responder,
        poster_name=full_name(response.post.student.user),
        post_details=post_details
    )

    # Delete the response and its post immediately
    try:
        response.post.delete()
    except Exception:
        pass
    response.delete()

    return JsonResponse({
        'success': True,
        'responder_name': responder_name,
        'post_details': post_details
    })

@login_required
def get_match_confirmation(request):
    student = Student.objects.get(user=request.user)

    # Check for any one-time ConfirmedMatch created when a poster confirmed a response
    cm = ConfirmedMatch.objects.filter(responder=student).order_by('-id').first()
    if cm:
        data = {
            'match': {
                'poster_name': cm.poster_name,
                'post_details': cm.post_details
            }
        }
        # remove the one-time record after returning it
        cm.delete()
        return JsonResponse(data)

    # Fallback: in case older confirmed responses exist (should be rare after migration)
    resp = Response.objects.select_related('post__student__user') \
        .filter(responder=student, status='confirmed') \
        .order_by('-id') \
        .first()

    if not resp:
        return JsonResponse({'match': None})

    # Only serve cached details to the responder after poster confirmation
    poster_name = resp.poster_name_cached or full_name(resp.post.student.user)
    details = resp.post_details_cached or ''

    return JsonResponse({
        'match': {
            'poster_name': poster_name,
            'post_details': details
        }
    })