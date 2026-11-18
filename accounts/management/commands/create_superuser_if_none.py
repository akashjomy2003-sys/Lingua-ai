import os
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    """
    Creates a superuser using environment variables if one doesn't already exist.
    Safe to run on every deploy — skips creation if the user already exists.

    Required env vars:
        DJANGO_SUPERUSER_USERNAME
        DJANGO_SUPERUSER_PASSWORD
        DJANGO_SUPERUSER_EMAIL  (optional)
    """

    help = 'Creates a superuser from env vars if none exists'

    def handle(self, *args, **options):
        User = get_user_model()

        username = os.environ.get('DJANGO_SUPERUSER_USERNAME')
        password = os.environ.get('DJANGO_SUPERUSER_PASSWORD')
        email    = os.environ.get('DJANGO_SUPERUSER_EMAIL', '')

        if not username or not password:
            self.stdout.write(self.style.WARNING(
                'DJANGO_SUPERUSER_USERNAME or DJANGO_SUPERUSER_PASSWORD not set. Skipping.'
            ))
            return

        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.SUCCESS(
                f'Superuser "{username}" already exists. Skipping.'
            ))
            return

        User.objects.create_superuser(
            username=username,
            email=email,
            password=password,
        )

        self.stdout.write(self.style.SUCCESS(
            f'Superuser "{username}" created successfully.'
        ))
