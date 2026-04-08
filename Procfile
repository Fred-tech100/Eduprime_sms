web: gunicorn eduprime_sms.wsgi:application --bind 0.0.0.0:$PORT --workers 2
worker: celery -A eduprime_sms worker -l info
beat: celery -A eduprime_sms beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
