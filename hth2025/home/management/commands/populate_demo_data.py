from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from home.models import Student, Location, Post, Response
from django.utils import timezone
from datetime import timedelta
import random

class Command(BaseCommand):
    help = 'Populate the database with demo students, posts, and responses'

    def handle(self, *args, **kwargs):
        #create demo users and students
        demo_students = [
            {'username': 'alice', 'initials': 'AL', 'first_name': 'Alice', 'last_name': 'Lee', 'class_year': '2026', 'gender': 'F', 'major': 'CS'},
            {'username': 'bob', 'initials': 'BO', 'first_name': 'Bob', 'last_name': 'Olsen', 'class_year': '2027', 'gender': 'M', 'major': 'ECON'},
            {'username': 'carol', 'initials': 'CA', 'first_name': 'Carol', 'last_name': 'Adams', 'class_year': '2028', 'gender': 'NB', 'major': 'PSYCH'},
            {'username': 'dirk', 'initials': 'DL', 'first_name': 'Dirk', 'last_name': 'Lee', 'class_year': '2026', 'gender': 'F', 'major': 'CS'},
            {'username': 'ellie', 'initials': 'EO', 'first_name': 'Ellie', 'last_name': 'Olsen', 'class_year': '2027', 'gender': 'M', 'major': 'ECON'},
            {'username': 'frankie', 'initials': 'FA', 'first_name': 'Frankie', 'last_name': 'Adams', 'class_year': '2028', 'gender': 'NB', 'major': 'PSYCH'},
        ]

        students = []
        for data in demo_students:
            user, _ = User.objects.get_or_create(username=data['username'], defaults={'first_name': data['first_name'], 'last_name': data['last_name']})
            student, _ = Student.objects.get_or_create(
                user=user,
                defaults={
                    'initials': data['initials'],
                    'first_name': data['first_name'],
                    'last_name': data['last_name'],
                    'class_year': data['class_year'],
                    'gender': data['gender'],
                    'major': data['major'],
                }
            )
            students.append(student)

        #locations
        locations = list(Location.objects.all())
        if not locations:
            self.stdout.write(self.style.WARNING("No locations found. Run seed_locations first."))
            return

        #posts
        for student in students:
            location = random.choice(locations)
            Post.objects.create(
                student=student,
                location=location,
                timestamp=timezone.now() - timedelta(minutes=random.randint(0, 10)),
                status='open',
                details=f"Chilling at {location.name}, come say hi!"
            )

        #responses
        posts = list(Post.objects.all())
        for student in students:
            available_posts = [p for p in posts if p.student != student]
            if available_posts:
                post = random.choice(available_posts)
                Response.objects.create(
                    post=post,
                    responder=student,
                    timestamp=timezone.now() - timedelta(minutes=random.randint(0, 10)),
                    status='pending'
                )

        self.stdout.write(self.style.SUCCESS("Demo data populated successfully."))
