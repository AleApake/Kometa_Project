from .base import *  # noqa

DEBUG = True
if not EMAIL_HOST_USER and os.environ.get("EMAIL_BACKEND", "") == "":
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
CELERY_TASK_ALWAYS_EAGER = os.environ.get("CELERY_TASK_ALWAYS_EAGER", "True").lower() == "true"
