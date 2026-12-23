"""
WSGI config for c4admin project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

env = os.environ.get("ENV")
if not env:
    raise SystemExit("ENV environment variable is missing. Exiting.")

os.environ.setdefault("DJANGO_SETTINGS_MODULE", f"settings.{env}")

application = get_wsgi_application()
