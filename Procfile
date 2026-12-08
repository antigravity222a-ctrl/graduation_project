web: sh -c "cd back-end && python manage.py migrate --no-input && python manage.py init_cloud_db && gunicorn graduation_project.wsgi --bind 0.0.0.0:${PORT:-8000}"
