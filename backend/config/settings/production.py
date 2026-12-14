import os
from django.core.exceptions import ImproperlyConfigured
from .base import *  # noqa

DEBUG = False

if not os.environ.get("DJANGO_SECRET_KEY"):
    raise ImproperlyConfigured("DJANGO_SECRET_KEY must be set in production.")
if not os.environ.get("JWT_SECRET"):
    raise ImproperlyConfigured("JWT_SECRET must be set in production.")
if not os.environ.get("QR_HMAC_SECRET"):
    raise ImproperlyConfigured("QR_HMAC_SECRET must be set in production.")

if os.environ.get("DJANGO_TEST_SQLITE") != "1":
    _db_host = os.environ.get("DB_HOST", "").strip().lower()
    if not _db_host or _db_host in {"localhost", "127.0.0.1", "::1"}:
        raise ImproperlyConfigured(
            "DB_HOST must point to your external Layerbase MariaDB host (not localhost) in production."
        )

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = os.environ.get("SECURE_SSL_REDIRECT", "True").lower() == "true"
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
