from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from home.models import Post, Response

class Command(BaseCommand):
    help = 'delete posts and responses older than 15 minutes'

    def handle(self, *args, **kwargs):
        cutoff = timezone.now() - timedelta(minutes=15)
        expired_posts = Post.objects.filter(timestamp__lt=cutoff)
        expired_responses = Response.objects.filter(timestamp__lt=cutoff)

        post_count = expired_posts.count()
        response_count = expired_responses.count()

        expired_posts.delete()
        expired_responses.delete()

        self.stdout.write(self.style.SUCCESS(f'deleted {post_count} expired posts and {response_count} expired responses'))