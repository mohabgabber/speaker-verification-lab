from pathlib import Path
import os
from re import X
from import_export.formats.base_formats import XLSX

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = os.getenv("SECRET_KEY")
DEBUG = os.getenv("DEBUG")
ALLOWED_HOSTS = ["*"]
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'application.apps.ApplicationConfig',
    'storages',
    'import_export',

]
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]
ROOT_URLCONF = 'core.urls'
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR/"templates"],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]
WSGI_APPLICATION = 'core.wsgi.application'
DATABASES = {'default': {'ENGINE': "django.db.backends.sqlite3",
                         'NAME': os.path.join(BASE_DIR, 'db', 'db.sqlite3'), }}
AUTH_PASSWORD_VALIDATORS = [{'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'}, {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'}, {
    'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'}, {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},]
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
if not DEBUG:
    STORAGES = {
        "default": {
            "BACKEND": "core.storages_backend.MediaStorage",
            "OPTIONS": {
                "bucket_name": os.getenv("S3_BUCKET_NAME"),
                "use_ssl": True,
                "region_name": os.getenv("S3_REGION_NAME"),
                "access_key": os.getenv("S3_ACCESS_KEY"),
                "secret_key": os.getenv("S3_SECRET_KEY"),
                "custom_domain": os.getenv("CLOUDFRONT_DOMAIN"),
            },
        },
        "staticfiles": {
            "BACKEND": "core.storages_backend.StaticStorage",
            "OPTIONS": {
                "bucket_name": os.getenv("S3_BUCKET_NAME"),
                "use_ssl": True,
                "region_name": os.getenv("S3_REGION_NAME"),
                "access_key": os.getenv("S3_ACCESS_KEY"),
                "secret_key": os.getenv("S3_SECRET_KEY"),
                "custom_domain": os.getenv("CLOUDFRONT_DOMAIN"),
            },
        }
    }
CLOUDFRONT_DOMAIN = os.getenv("CLOUDFRONT_DOMAIN")
STATIC_URL = '/static/'
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
STATIC_ROOT = os.path.join(BASE_DIR, 'staticroot')
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]
LOGIN_URL = "/accounts/"
CSRF_TRUSTED_ORIGINS = [
    "http://vcd.shared.cyberhotline.net",
    "https://vcd.shared.cyberhotline.net",
    "http://localhost:8000",
    "http://127.0.0.1:8000"
]
CORS_ALLOW_ALL_ORIGINS = True
IMPORT_EXPORT_FORMATS = [XLSX]
