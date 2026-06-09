from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent

# .env faylini o'qish (python-dotenv o'rnatilmagan bo'lsa oddiy usul bilan)
def read_env(env_file=None):
    env_path = env_file or BASE_DIR / '.env'
    env_vars = {}
    if env_path.exists():
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, _, value = line.partition('=')
                    env_vars[key.strip()] = value.strip()
    return env_vars

_env = read_env()

def env(key, default=None):
    return _env.get(key, os.environ.get(key, default))


# ============================================
# Asosiy sozlamalar
# ============================================
SECRET_KEY = env('SECRET_KEY', 'django-insecure-fallback-key-please-change-in-production')

DEBUG = env('DEBUG', 'True') == 'True'

ALLOWED_HOSTS = env('ALLOWED_HOSTS', '*').split(',')


# ============================================
# Ilovalar
# ============================================
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'accounts',
    'attendance',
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

ROOT_URLCONF = 'attendance_system.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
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

WSGI_APPLICATION = 'attendance_system.wsgi.application'


# ============================================
# Ma'lumotlar bazasi
# ============================================
# Railway DATABASE_URL orqali ulanish
DATABASE_URL = env('DATABASE_URL', None)

if DATABASE_URL:
    import dj_database_url
    DATABASES = {
        'default': dj_database_url.config(default=DATABASE_URL, conn_max_age=600)
    }
else:
    DB_ENGINE = env('DB_ENGINE', 'django.db.backends.sqlite3')
    if DB_ENGINE == 'django.db.backends.sqlite3':
        DATABASES = {
            'default': {
                'ENGINE': DB_ENGINE,
                'NAME': BASE_DIR / env('DB_NAME', 'db.sqlite3'),
            }
        }
    else:
        DATABASES = {
            'default': {
                'ENGINE': DB_ENGINE,
                'NAME': env('DB_NAME', 'attendance_db'),
                'USER': env('DB_USER', 'postgres'),
                'PASSWORD': env('DB_PASSWORD', ''),
                'HOST': env('DB_HOST', 'localhost'),
                'PORT': env('DB_PORT', '5432'),
            }
        }


# ============================================
# Autentifikatsiya
# ============================================
AUTH_PASSWORD_VALIDATORS = []

AUTH_USER_MODEL = 'accounts.CustomUser'

LOGIN_URL = 'accounts:admin_login'


# ============================================
# Til va vaqt mintaqasi
# ============================================
LANGUAGE_CODE = env('LANGUAGE_CODE', 'uz')
TIME_ZONE = env('TIME_ZONE', 'Asia/Tashkent')
USE_I18N = True
USE_TZ = True


# ============================================
# Statik va media fayllar
# ============================================
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

# ============================================
# Xavfsizlik sozlamalari (production)
# ============================================
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

# Railway uchun CSRF sozlamalari
CSRF_TRUSTED_ORIGINS = env('CSRF_TRUSTED_ORIGINS', '').split(',') if env('CSRF_TRUSTED_ORIGINS', '') else []

# Railway URL qo'shish
railway_url = env('RAILWAY_STATIC_URL', None)
if railway_url:
    CSRF_TRUSTED_ORIGINS.append(f'https://{railway_url}')

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
