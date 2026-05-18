import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BASE_DIR.parent

load_dotenv(ROOT_DIR / ".env")

env_file = os.getenv("BIZSUITE_ENV_FILE")
if env_file:
    load_dotenv(env_file)


def root_relative_path(value):
    path = Path(value)
    return path if path.is_absolute() else ROOT_DIR / path


SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "dev-only-change-me")
DEBUG = os.getenv("DJANGO_DEBUG", "1") == "1"

ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost").split(",")
    if host.strip()
]

# 动态添加前端应用域名配置
app_domain = os.getenv("VITE_APP_DOMAIN")
if app_domain:
    ALLOWED_HOSTS.append(app_domain)

if DEBUG:
    ALLOWED_HOSTS.append("testserver")


DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

THIRD_PARTY_APPS = [
    "corsheaders",
    "rest_framework",
]

LOCAL_APPS = [
    "apps.accounts.apps.AccountsConfig",
    "apps.partners",
    "apps.products",
    "apps.documents",
    "apps.inventory",
    "apps.finance",
    "apps.production",
    "apps.imports",
    "apps.reports",
    "apps.system",
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"


DATA_DIR = root_relative_path(
    os.getenv("BIZSUITE_DATA_DIR", os.getenv("JXC_DATA_DIR", "data"))
)
MEDIA_ROOT = root_relative_path(
    os.getenv("BIZSUITE_MEDIA_DIR", os.getenv("JXC_MEDIA_DIR", DATA_DIR / "media"))
)
BACKUP_ROOT = root_relative_path(
    os.getenv("BIZSUITE_BACKUP_DIR", os.getenv("JXC_BACKUP_DIR", DATA_DIR / "backups"))
)

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": root_relative_path(
            os.getenv(
                "BIZSUITE_DB_PATH",
                os.getenv("JXC_DB_PATH", DATA_DIR / "app.sqlite3"),
            )
        ),
        "OPTIONS": {
            "transaction_mode": "IMMEDIATE",
        },
    }
}


AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "UserAttributeSimilarityValidator"
        ),
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


LANGUAGE_CODE = "zh-hans"
TIME_ZONE = "Asia/Shanghai"
USE_I18N = True
USE_TZ = True


STATIC_URL = "/static/"
STATIC_ROOT = ROOT_DIR / "staticfiles"
FRONTEND_DIST_DIR = ROOT_DIR / "frontend" / "dist"
STATICFILES_DIRS = [FRONTEND_DIST_DIR] if FRONTEND_DIST_DIR.exists() else []
STORAGES = {
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

MEDIA_URL = "/media/"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

BIZSUITE_APP_NAME = os.getenv("BIZSUITE_APP_NAME", "BizSuite")
BIZSUITE_APP_TITLE = os.getenv("BIZSUITE_APP_TITLE", "企业经营管理平台")
BIZSUITE_COMPANY_NAME = os.getenv("BIZSUITE_COMPANY_NAME", "未配置公司名称")
BIZSUITE_APP_VERSION = os.getenv("BIZSUITE_APP_VERSION", "0.1.0")


REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "apps.accounts.authentication.CsrfExemptSessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 50,
}

CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "DJANGO_CORS_ALLOWED_ORIGINS",
        "http://127.0.0.1:5173,http://localhost:5173",
    ).split(",")
    if origin.strip()
]

# 动态添加前端应用域名的CORS支持
app_domain = os.getenv("VITE_APP_DOMAIN")
if app_domain:
    CORS_ALLOWED_ORIGINS.append(f"http://{app_domain}:5173")

CSRF_TRUSTED_ORIGINS = CORS_ALLOWED_ORIGINS

LOGIN_URL = "/admin/login/"
