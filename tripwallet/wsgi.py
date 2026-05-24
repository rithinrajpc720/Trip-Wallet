"""WSGI config for Trip Wallet project."""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tripwallet.settings')
application = get_wsgi_application()
