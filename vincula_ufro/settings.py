"""
Configuración de Django para el proyecto vincula_ufro.

Los valores que cambian entre entornos se leen de variables de entorno
(archivo .env en Docker). Los valores por defecto corresponden a producción,
salvo SECRET_KEY, que debe definirse siempre fuera de desarrollo.

Referencia: https://docs.djangoproject.com/en/5.2/ref/settings/
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def env_bool(nombre, defecto=False):
    """Lee una variable de entorno booleana ('1', 'true', 'yes', 'on')."""
    valor = os.environ.get(nombre)
    if valor is None:
        return defecto
    return valor.strip().lower() in ('1', 'true', 'yes', 'on', 'si', 'sí')


def env_list(nombre, defecto):
    """Lee una lista separada por comas desde una variable de entorno."""
    valor = os.environ.get(nombre)
    if not valor:
        return defecto
    return [item.strip() for item in valor.split(',') if item.strip()]


# --- Seguridad básica -------------------------------------------------------

SECRET_KEY = os.environ.get('SECRET_KEY', 'clave-desarrollo-local')

DEBUG = env_bool('DEBUG', False)

ALLOWED_HOSTS = env_list(
    'ALLOWED_HOSTS', ['srv-vincula.ufro.cl', '200.13.6.135', 'localhost']
)

CSRF_TRUSTED_ORIGINS = env_list(
    'CSRF_TRUSTED_ORIGINS', ['https://srv-vincula.ufro.cl']
)


# --- Aplicaciones -----------------------------------------------------------

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'whitenoise.runserver_nostatic',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework.authtoken',
    'django_filters',
    'drf_spectacular',
    'import_export',
    'dbbackup',
    'api',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'vincula_ufro.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'vincula_ufro.wsgi.application'


# --- Base de datos ----------------------------------------------------------
# SQLITE_PATH permite guardar la base fuera del código (p. ej. /app/data en Docker).

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.environ.get('SQLITE_PATH', str(BASE_DIR / 'db.sqlite3')),
    }
}


# --- Contraseñas ------------------------------------------------------------

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# --- Internacionalización ---------------------------------------------------

LANGUAGE_CODE = 'es'
TIME_ZONE = 'America/Santiago'
USE_I18N = True
USE_TZ = True


# --- Archivos estáticos y almacenamiento -------------------------------------

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'static'

# Carpeta de respaldos de django-dbbackup (comando: python manage.py dbbackup)
DBBACKUP_DIR = os.environ.get('DBBACKUP_DIR', str(BASE_DIR / 'backups'))
DBBACKUP_CLEANUP_KEEP = int(os.environ.get('DBBACKUP_CLEANUP_KEEP', '30'))

STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage',
    },
    'dbbackup': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
        'OPTIONS': {'location': DBBACKUP_DIR},
    },
}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# --- Django REST Framework ---------------------------------------------------

REST_FRAMEWORK = {
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'DEFAULT_FILTER_BACKENDS': [
        'django_filters.rest_framework.DjangoFilterBackend',
    ],
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.TokenAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    # Paginación opcional: sin ?limit= la respuesta sigue siendo una lista
    # completa (compatible con los consumidores actuales). Con ?limit=&offset=
    # se devuelve {count, next, previous, results}.
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.LimitOffsetPagination',
    'PAGE_SIZE': None,
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': os.environ.get('THROTTLE_ANON', '30/minute'),
        'user': os.environ.get('THROTTLE_USER', '5000/hour'),
    },
}

SPECTACULAR_SETTINGS = {
    'TITLE': 'VinculaUFRO API',
    'DESCRIPTION': 'API de solo lectura con datos de académicos, publicaciones y proyectos.',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'SERVE_PERMISSIONS': ['rest_framework.permissions.IsAuthenticated'],
}


# --- Seguridad detrás del proxy (Caddy) -------------------------------------
# Caddy termina TLS y reenvía X-Forwarded-Proto.

SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'

if not DEBUG:
    SESSION_COOKIE_SECURE = env_bool('SESSION_COOKIE_SECURE', True)
    CSRF_COOKIE_SECURE = env_bool('CSRF_COOKIE_SECURE', True)
    SECURE_HSTS_SECONDS = int(os.environ.get('SECURE_HSTS_SECONDS', '3600'))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = False
    SECURE_HSTS_PRELOAD = False


# --- Logs -------------------------------------------------------------------
# Todo va a stdout para verlo con `docker compose logs web`.

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'simple': {
            'format': '{asctime} {levelname} {name}: {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': os.environ.get('LOG_LEVEL', 'INFO'),
    },
    'loggers': {
        'django.request': {
            'handlers': ['console'],
            'level': 'WARNING',
            'propagate': False,
        },
    },
}

# Avisos de `check --deploy` revisados y aceptados:
# - W008: Caddy ya redirige HTTP a HTTPS.
# - W005/W021: no se fuerza HSTS en todos los subdominios de ufro.cl.
SILENCED_SYSTEM_CHECKS = ['security.W005', 'security.W008', 'security.W021']
