"""
SIGAI — Production Settings (OWASP A05)
HTTPS mandatory, strict CORS, security headers, PostgreSQL.
"""

from .base import *  # noqa: F401,F403
from decouple import config, Csv
from django.core.exceptions import ImproperlyConfigured
from urllib.parse import urlsplit


if SECRET_KEY.startswith('django-insecure-'):
    raise ImproperlyConfigured(
        'SECRET_KEY must be explicitly configured in production.'
    )
if not FERNET_KEY:
    raise ImproperlyConfigured(
        'FERNET_KEY must be explicitly configured in production.'
    )
if not JWT_SIGNING_KEY:
    raise ImproperlyConfigured(
        'JWT_SIGNING_KEY must be explicitly configured in production '
        '(must differ from SECRET_KEY).'
    )
if JWT_SIGNING_KEY == SECRET_KEY:
    raise ImproperlyConfigured(
        'JWT_SIGNING_KEY must not be the same value as SECRET_KEY.'
    )

EMAIL_BACKEND = config('EMAIL_BACKEND', default='django.core.mail.backends.smtp.EmailBackend')
EMAIL_HOST = config('EMAIL_HOST', default='')
SITE_URL = config('SITE_URL', default='').rstrip('/')
site = urlsplit(SITE_URL)
if (site.scheme != 'https' or not site.hostname or site.username or site.password
        or site.query or site.fragment or site.path):
    raise ImproperlyConfigured('SITE_URL must be the public HTTPS frontend origin, without a path.')
if EMAIL_USE_TLS and EMAIL_USE_SSL:
    raise ImproperlyConfigured('Choose EMAIL_USE_TLS or EMAIL_USE_SSL, not both.')
if EMAIL_TIMEOUT <= 0:
    raise ImproperlyConfigured('EMAIL_TIMEOUT must be positive.')
if not 60 <= PASSWORD_RESET_TIMEOUT <= 86400 or not 1 <= PASSWORD_RESET_COOLDOWN <= 3600:
    raise ImproperlyConfigured('Invalid password reset expiration or cooldown.')
if EMAIL_BACKEND == 'django.core.mail.backends.smtp.EmailBackend':
    if not EMAIL_HOST or not config('DEFAULT_FROM_EMAIL', default=''):
        raise ImproperlyConfigured('SMTP requires EMAIL_HOST and DEFAULT_FROM_EMAIL.')
    if not (EMAIL_USE_TLS or EMAIL_USE_SSL):
        raise ImproperlyConfigured('Production SMTP must use TLS or SSL.')

# ---------------------------------------------------------------------------
# Debug
# ---------------------------------------------------------------------------
DEBUG = False
ALLOWED_HOSTS = config('ALLOWED_HOSTS', cast=Csv(), default='actifs.ministere.ma')
ALLOWED_HOSTS += ['127.0.0.1']  # Container-local readiness probe.

# ---------------------------------------------------------------------------
# Database — PostgreSQL 15+
# ---------------------------------------------------------------------------
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config('DB_NAME', default='sigai'),
        'USER': config('DB_USER', default='sigai_user'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST': config('DB_HOST', default='localhost'),
        'PORT': config('DB_PORT', default='5432'),
        'OPTIONS': {
            'sslmode': config('DB_SSLMODE', default='verify-full'),
        },
    }
}

if DATABASES['default']['OPTIONS']['sslmode'] not in {'require', 'verify-ca', 'verify-full'}:
    raise ImproperlyConfigured('Production PostgreSQL connections must use TLS.')
DB_SSLROOTCERT = config('DB_SSLROOTCERT', default='')
if DB_SSLROOTCERT:
    DATABASES['default']['OPTIONS']['sslrootcert'] = DB_SSLROOTCERT

# ---------------------------------------------------------------------------
# Security (OWASP A05)
# ---------------------------------------------------------------------------
SECURE_SSL_REDIRECT = True
SECURE_REDIRECT_EXEMPT = [r'^healthz/$']
SECURE_HSTS_SECONDS = 31536000  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
CSRF_COOKIE_SAMESITE = 'Lax'
X_FRAME_OPTIONS = 'DENY'
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'

# Only trust the client-supplied X-Forwarded-Proto header (and therefore
# treat the request as already-HTTPS, skipping SECURE_SSL_REDIRECT) when a
# trusted reverse proxy is actually configured to set/overwrite it — same
# reasoning as TRUSTED_PROXY_COUNT for X-Forwarded-For in config/utils.py.
# Without this guard, a client that can reach Django directly could set
# this header itself and bypass the HTTPS redirect and secure-cookie logic.
if TRUSTED_PROXY_COUNT > 0:
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Required so that browser-originated, cookie-authenticated requests (e.g.
# the Django admin login) from the production frontend origin are accepted;
# has no effect on the JWT-authenticated API itself, which does not use
# session cookies.
CSRF_TRUSTED_ORIGINS = config('CSRF_TRUSTED_ORIGINS', cast=Csv(), default='')

# ---------------------------------------------------------------------------
# CORS — Restrictive in production (OWASP A05)
# ---------------------------------------------------------------------------
CORS_ALLOWED_ORIGINS = config(
    'CORS_ALLOWED_ORIGINS',
    cast=Csv(),
    default='https://actifs.ministere.ma'
)
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_METHODS = ['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS']
CORS_ALLOW_HEADERS = [
    'content-type',
    'x-requested-with',
    'authorization',
    'x-request-timestamp',
]
CORS_EXPOSE_HEADERS = ['content-length', 'content-type']

# ---------------------------------------------------------------------------
# Cache — shared backend required in production (OWASP A04/A07)
# The default LocMemCache from base.py is per-process. A production
# deployment normally runs several WSGI worker processes, so brute-force
# lockout counters, the login throttle, and the DDoS request/block counters
# would each live in an isolated, per-worker cache — an attacker can defeat
# all of them simply by sending enough requests to land on different
# workers. Redis gives every worker a shared, consistent view.
# ---------------------------------------------------------------------------
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': config('REDIS_URL', default='redis://redis:6379/1'),
    }
}

# ---------------------------------------------------------------------------
# Static files — served directly by the app container via WhiteNoise so the
# image is self-contained; a fronting reverse proxy can still cache them.
# Media (user-uploaded attachments) is deliberately NOT served this way —
# see assets/views.py PieceJointeViewSet.download, which enforces the same
# per-direction authorization as the rest of the API.
# ---------------------------------------------------------------------------
STATIC_ROOT = BASE_DIR / 'staticfiles'
STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
    },
}
