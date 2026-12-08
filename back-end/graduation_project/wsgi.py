import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'graduation_project.settings')
application = get_wsgi_application()

# Auto-initialize database on cloud startup (migrations, initial products, default admin)
try:
    from django.core.management import call_command
    from django.db import OperationalError
    from apps.store.models import Product

    needs_migrate = bool(os.environ.get('PORT'))
    if not needs_migrate:
        try:
            Product.objects.exists()
        except OperationalError:
            needs_migrate = True

    if needs_migrate:
        call_command('migrate', '--no-input', verbosity=0)

    call_command('init_cloud_db', verbosity=0)
except Exception as exc:
    print(f'[YARA WSGI INIT] Warning: {exc}')
