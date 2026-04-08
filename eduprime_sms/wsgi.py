"""WSGI config for EduPrime SMS"""
import os
from django.core.wsgi import get_wsgi_application
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eduprime_sms.settings')
application = get_wsgi_application()
