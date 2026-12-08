import os
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import BaseCommand
from apps.store.models import Product


class Command(BaseCommand):
    help = 'Initialize products fixture and default admin user if missing (safe for cloud deploys).'

    def handle(self, *args, **options):
        if not Product.objects.exists():
            fixture_path = settings.BASE_DIR / 'fixtures' / 'initial_data.json'
            self.stdout.write('Loading initial store & customizer data...')
            call_command('loaddata', str(fixture_path))
            self.stdout.write(self.style.SUCCESS('Initial fixture data loaded.'))
        else:
            self.stdout.write('Products already exist; skipping fixture load.')

        User = get_user_model()
        if not User.objects.filter(is_superuser=True).exists():
            username = os.environ.get('DJANGO_SUPERUSER_USERNAME', 'admin')
            email = os.environ.get('DJANGO_SUPERUSER_EMAIL', 'admin@yara.local')
            password = os.environ.get('DJANGO_SUPERUSER_PASSWORD', 'YaraAdmin2026!')
            User.objects.create_superuser(username=username, email=email, password=password)
            self.stdout.write(self.style.SUCCESS(f'Superuser "{username}" created.'))
        else:
            self.stdout.write('Superuser already exists; skipping.')
