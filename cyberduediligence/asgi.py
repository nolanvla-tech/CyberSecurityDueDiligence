"""ASGI config for CyberDueDiligence."""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cyberduediligence.settings")

application = get_asgi_application()
