from django.db import models
from django.contrib.auth.models import User
from datetime import timedelta
from django.utils import timezone

CLASS_YEAR_CHOICES = [
    ('2026', '2026'),
    ('2027', '2027'),
    ('2028', '2028'),
    ('2029', '2029'),
]

GENDER_CHOICES = [
    ('M', 'Man'),
    ('F', 'Woman'),
    ('NB', 'Nonbinary'),
    ('O', 'Other'),
]

class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    initials = models.CharField(max_length=5, blank=False)
    first_name = models.CharField(max_length=50, blank=False)
    last_name = models.CharField(max_length=50, blank=False)
    class_year = models.CharField(max_length=5, choices=CLASS_YEAR_CHOICES, blank=False)
    major = models.CharField(max_length=50, blank=True)
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES, blank=False)

    def has_active_response(self):
        return Response.objects.filter(responder=self, status='pending').exists()

class Location(models.Model):
    code = models.CharField(max_length=5, unique=True)
    name = models.CharField(max_length=100)
    latitude = models.FloatField(null=True, blank=True) # for map integration
    longitude = models.FloatField(null=True, blank=True)

    def __str__(self):
        return self.name

POST_DURATION = 15

class Post(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    location = models.ForeignKey(Location, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default="open")
    details = models.TextField(blank=True)

    def is_expired(self):
        return timezone.now() > self.timestamp + timedelta(minutes=POST_DURATION)

class Response(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="responses")
    responder = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="responses_made")
    status = models.CharField(
        max_length=20,
        choices=[("pending", "Pending"), ("confirmed", "Confirmed"), ("canceled", "Canceled")],
        default="pending"
    )
    timestamp = models.DateTimeField(auto_now_add=True)
    # cached fields set when a poster confirms a response so the responder can be notified
    poster_name_cached = models.CharField(max_length=150, blank=True)
    post_details_cached = models.TextField(blank=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)


class ConfirmedMatch(models.Model):
    """Temporary record created when a poster confirms a response.
    The responder polls `get_match_confirmation` which returns this data once and then it is removed.
    This allows deleting the Post and Response immediately while still notifying the responder.
    """
    responder = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='confirmed_matches')
    poster_name = models.CharField(max_length=150)
    post_details = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"ConfirmedMatch to {self.responder} by {self.poster_name}"

