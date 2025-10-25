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
    class_year = models.IntegerField(max_length=4, choices=CLASS_YEAR_CHOICES, blank=False)
    major = models.CharField(max_length=50, blank=True)
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES, blank=False)
    profile_photo = models.ImageField(upload_to='profiles/', null=True, blank=False)

    def has_active_response(self):
        return Response.objects.filter(responder=self, status='pending').exists()

class Location(models.Model):
    code = models.CharField(max_length=5, unique=True)
    name = models.CharField(max_length=100)
    latitude = models.FloatField(null=True, blank=True) # for map integration
    longitude = models.FloatField(null=True, blank=True)

    def __str__(self):
        return self.name

#use this data migration with this list to populate Location class objects
locations = [
    {'code':'TL', 'name':'Tully Cafe', 'latitude':42.33445098176401, 'longitude': -71.16913562797124},
    {'code':'CB', 'name':'Chocolate Bar (Stokes)', 'latitude':42.33430247508045, 'longitude':-71.1712543326758},
    {'code':'RT', 'name':'The Rat (Lyons)', 'latitude':42.3348332749909, 'longitude':-71.17123855309578},
    {'code':'LL', 'name':'Lower Live', 'latitude':42.338111793023224, 'longitude':-71.16782851337717},
    {'code':'EN', 'name':"Eagle's Nest", 'latitude':42.33346219457678, 'longitude':-71.17145809442847},
    {'code':'MC', 'name':'McElroy Commons', 'latitude':42.33326812631404, 'longitude':-71.17242290476533},
    {'code':'HS', 'name':'Hillside Cafe', 'latitude':42.33630030658416, 'longitude':-71.16838300049551},
    {'code':'ST', 'name':'Stuart Dining Hall', 'latitude':42.34191678036806, 'longitude':-71.19392436801918},
]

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
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    responder = models.ForeignKey(Student, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default="pending")

