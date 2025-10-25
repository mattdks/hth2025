from django.core.management.base import BaseCommand
from home.models import Post, Response
from datetime import timedelta
from django.utils import timezone

class Command(BaseCommand):
    help = 'delete posts and responses older than 15 minutes'

    def handle(self, *args, **kwargs):
        cutoff = timezone.now() - timedelta(minutes=15)
        active_posts = Post.objects.filter(timestamp__gt=cutoff)
        active_responses = Response.objects.filter(timestamp__gt=cutoff)

        post_count = active_posts.count()
        response_count = active_responses.count()

        post_count = active_posts.count()
        response_count = active_responses.count()

        self.stdout.write(self.style.SUCCESS(f'There are {post_count} active posts and {response_count} active responses'))
        self.stdout.write("Active Posts:")
        self.stdout.write("-" * 80)
        self.stdout.write(f"{'Student':<10} {'Location':<25} {'Time':<20} {'Status':<10}")
        self.stdout.write("-" * 80)
        for post in active_posts:
            self.stdout.write(f"{post.student.initials:<10} {post.location.name:<25} {post.timestamp.strftime('%Y-%m-%d %H:%M'):<20} {post.status:<10}")
        self.stdout.write("-" * 80 + "\n")

        self.stdout.write("Active Responses:")
        self.stdout.write("-" * 80)
        self.stdout.write(f"{'Responder':<10} {'Post Location':<25} {'Time':<20} {'Status':<10}")
        self.stdout.write("-" * 80)
        for response in active_responses:
            self.stdout.write(f"{response.responder.initials:<10} {response.post.location.name:<25} {response.timestamp.strftime('%Y-%m-%d %H:%M'):<20} {response.status:<10}")
        self.stdout.write("-" * 80 + "\n")