import os
from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.contrib.auth import get_user_model


class Command(BaseCommand):
    """
    Loads the initial_data fixture only if the database has no users yet.
    Safe to run on every deploy — skips if data already exists.
    """

    help = 'Loads initial data fixture if the database is empty'

    def handle(self, *args, **options):
        User = get_user_model()

        if User.objects.exists():
            self.stdout.write(self.style.SUCCESS(
                'Database already has users. Skipping fixture load.'
            ))
            return

        fixture_path = os.path.join(
            os.path.dirname(__file__),
            '..', '..', 'fixtures', 'initial_data.json'
        )

        if not os.path.exists(fixture_path):
            self.stdout.write(self.style.WARNING(
                'No fixture file found. Skipping.'
            ))
            return

        self.stdout.write('Loading initial data fixture...')
        call_command('loaddata', fixture_path, verbosity=1)
        self.stdout.write(self.style.SUCCESS('Initial data loaded successfully.'))
