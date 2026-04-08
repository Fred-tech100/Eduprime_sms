"""
EduPrime SMS - Celery Configuration
For background tasks: PDF generation, SMS notifications, bulk operations
"""
import os
from celery import Celery
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eduprime_sms.settings')

app = Celery('eduprime_sms')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks(lambda: settings.INSTALLED_APPS)


@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
