"""Development settings — used on your own machine while building the project."""

from .base import *  # noqa

DEBUG = True

ALLOWED_HOSTS = ["*"]

# Local disk storage for media in development — no S3/R2 account needed
# just to build and test features.
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
