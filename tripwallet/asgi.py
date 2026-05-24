"""ASGI config for Trip Wallet project."""
import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tripwallet.settings')
application = get_asgi_application()
