"""
Production settings.

Everything here is driven by environment variables — nothing sensitive is
hard-coded. See .env.example at the project root for the full list of
variables this file expects.
"""

from .base import *  # noqa

DEBUG = False

ALLOWED_HOSTS = env.list("ALLOWED_HOSTS")  # must be set explicitly in prod

# --- Security hardening -----------------------------------------------------
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

# --- Media storage: S3-compatible object storage (Cloudflare R2 or AWS S3) -
# django-storages talks to any S3-compatible backend, so R2 and S3 both work
# with the same settings — only the credentials/endpoint differ.
STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3.S3Storage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

AWS_ACCESS_KEY_ID = env("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = env("AWS_SECRET_ACCESS_KEY")
AWS_STORAGE_BUCKET_NAME = env("AWS_STORAGE_BUCKET_NAME")
AWS_S3_ENDPOINT_URL = env("AWS_S3_ENDPOINT_URL")  # R2 endpoint, or leave unset for AWS S3
AWS_S3_CUSTOM_DOMAIN = env("AWS_S3_CUSTOM_DOMAIN", default=None)  # optional CDN domain
AWS_DEFAULT_ACL = None
AWS_S3_FILE_OVERWRITE = False
AWS_QUERYSET_PAGINATION = True

# WhiteNoise serves static files directly from the app server — simple and
# avoids paying for a separate static-file host at this project's scale.
MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")
