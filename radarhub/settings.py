"""
Django settings for radarhub project.
"""

import os
import glob
import json

from pathlib import Path

from common.cosmetics import colored_variables
from common.util import load_env_var, str_to_bool_permissive, hash_files, get_webpack_entries

VERBOSE = 1
SIMULATE = False

# SECURITY WARNING    SECURITY WARNING    SECURITY WARNING    SECURITY WARNING
# SECURITY WARNING
# SECURITY WARNING    Do not run with DEBUG = True in production!
# SECURITY WARNING
# SECURITY WARNING    SECURITY WARNING    SECURITY WARNING    SECURITY WARNING

DEBUG = str_to_bool_permissive(os.getenv("DJANGO_DEBUG", "False"))
USE_SQLITE = str_to_bool_permissive(os.getenv("DJANGO_USE_SQLITE", "False"))

if DEBUG:
    VERBOSE = 2

# Production should not have SIMULATE
if not DEBUG:
    SIMULATE = False

# Disable Python random has seed
os.environ["PYTHONHASHSEED"] = "0"

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
RECEPTION_DIR = BASE_DIR / "reception"
LOG_DIR = os.path.expanduser("~/logs") if DEBUG else "/var/log/radarhub"

if not os.path.isdir(LOG_DIR):
    print(f"Creating directory {LOG_DIR} ...")
    os.makedirs(LOG_DIR)

# User settings
CONFIG_DIR = Path("/etc/radarhub") if os.path.exists("/etc/radarhub") else BASE_DIR / "config"
file = CONFIG_DIR / "settings.json"
user_settings = json.load(open(file, "r")) if os.path.exists(file) else {}

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = load_env_var("RH_DJANGO_SECRET", "django-insecure-5zk9_rg=98@@h+e6*iw63l9h*v_bo9+_xum)")

ALLOWED_HOSTS = ["*"]

# Application definition

INSTALLED_APPS = [
    "channels",
    "daphne",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",
    "django_eventstream",
    "webpack_loader",
    "allauth",
    "allauth.account",
    "allauth.socialaccount",
    "allauth.socialaccount.providers.google",
    "allauth.socialaccount.providers.apple",
    "allauth.socialaccount.providers.facebook",
    "frontend.apps.FrontendConfig",
    "backhaul.apps.BackhaulConfig",
    "reception.apps.ReceptionConfig",
]

MIDDLEWARE = [
    "django_grip.GripMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "allauth.account.middleware.AccountMiddleware",
]

ROOT_URLCONF = "radarhub.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [FRONTEND_DIR / "templates/frontend"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# GRIP_URL = "http://localhost:5561"

WSGI_APPLICATION = "radarhub.wsgi.application"

# Database
# If both environmental variables and user settings are provided,
# user settings will override environment variables.

PG_NAME = load_env_var("RH_DATABASE_NAME", "radarhub")
PG_HOST = load_env_var("RH_DATABASE_HOST", "localhost")
PG_PORT = load_env_var("RH_DATABASE_PORT", "5432")
PG_USER = load_env_var("RH_DATABASE_USER", "")
PG_PASS = load_env_var("RH_DATABASE_PASS", "")

user_database_settings = user_settings.get("database", {})
PG_NAME = user_database_settings.get("name", PG_NAME)
PG_HOST = user_database_settings.get("host", PG_HOST)
PG_PORT = user_database_settings.get("port", PG_PORT)
PG_USER = user_database_settings.get("user", PG_USER)
PG_PASS = user_database_settings.get("pass", PG_PASS)

if USE_SQLITE:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "database/db.sqlite3",
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": PG_NAME,
            "HOST": PG_HOST,
            "PORT": PG_PORT,
            "USER": PG_USER,
            "PASSWORD": PG_PASS,
        }
    }
    if not PG_USER or not PG_PASS:
        print("WARNING: Database user or password not set.")

# Password validation
# https://docs.djangoproject.com/en/3.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Internationalization
# https://docs.djangoproject.com/en/3.2/topics/i18n/

LANGUAGE_CODE = "en-us"

TIME_ZONE = "UTC"

USE_I18N = True

USE_L10N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/3.2/howto/static-files/

STATIC_URL = "/static/"
STATIC_ROOT = "/var/www/html/static/"

# Default primary key field type
# https://docs.djangoproject.com/en/3.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Channels
ASGI_APPLICATION = "radarhub.asgi.application"

# Channels Redis
# https://channels.readthedocs.io/en/stable/topics/channel_layers.html
CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels_redis.core.RedisChannelLayer",
        "CONFIG": {
            "hosts": [os.environ.get("RH_REDIS_HOSTPORT", ("127.0.0.1", 6379))],
            "capacity": 1000,
            "channel_capacity": {
                "http.request": 200,
                "websocket.send*": 50,
            },
        },
    }
}

# Software version & branch
#
# Extract from frontend/package.json

file = FRONTEND_DIR / "package.json"
VERSION = json.load(open(file)).get("version", "0.0.0") if os.path.exists(file) else "0.0.0"
# BRANCH = os.popen("git rev-parse --abbrev-ref HEAD").read().strip()

# Radar Collection
#
# RADARS = { '_PATHWAY_': {'name': _NAME_, 'prefix': '_PREFIX_', 'summary': '_SCAN_FOR_SUMMARY_' } }

RADARS = {
    "demo": {"name": "Demo", "prefix": "DX", "folder": "Demo", "summary": "E4.0"},
}
RADARS.update(user_settings.get("radars", {}))

# FIFO source to list for new files for fifo2db.py
#
# FIFO = { 'tcp': '_IP_ADDRESS_:_PORT_' } or { 'pipe': '/tmp/radarhub.fifo' }

FIFO = user_settings.get("fifo", {"pipe", "/tmp/radarhub.fifo"})

# DATASHOP source
#
# DATASHOP = "", "localhost" or another IP address, e.g., "10.197.14.52"

DATASHOP = user_settings.get("datashop", os.environ.get("RH_DATASHOP_HOST", ""))


# Prevent HttpResponse 301 for permanent forwards
# APPEND_SLASH = False

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "django.channels.server": {
            "level": "INFO",
            "class": "logging.StreamHandler",
        }
    },
    "loggers": {
        "django.channels.server": {
            "handlers": ["django.channels.server"],
            "level": "INFO",
            "propagate": False,
        },
    },
}

#

CSRF_TRUSTED_ORIGINS = user_settings.get("csrf_trusted_origins", ["https://radarhub.arrc.ou.edu"])

LOGIN_REDIRECT_URL = "/"

# Allauth
# https://django-allauth.readthedocs.io/en/latest/index.html

AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "allauth.account.auth_backends.AuthenticationBackend",
]

SITE_ID = 1

ACCOUNT_UNIQUE_EMAIL = True

# ACCOUNT_EMAIL_REQUIRED = True

# ACCOUNT_USERNAME_REQUIRED = False
ACCOUNT_SIGNUP_FIELDS = ["email*"]

ACCOUNT_LOGIN_METHODS = {"email"}

ACCOUNT_USER_MODEL_USERNAME_FIELD = "username"

SOCIALACCOUNT_QUERY_EMAIL = True

SOCIALACCOUNT_PROVIDERS = {"google": {"SCOPE": ["profile", "email"], "AUTH_PARAMS": {"access_type": "online"}}}

# if "socialaccounts" in user_settings:
#     SOCIALACCOUNT_PROVIDERS = user_settings["socialaccounts"]

# if "facebook" in SOCIALACCOUNT_PROVIDERS:
#     for key in ["EXCHANGE_TOKEN", "VERIFIED_EMAIL"]:
#         SOCIALACCOUNT_PROVIDERS["facebook"][key] = bool(SOCIALACCOUNT_PROVIDERS["facebook"][key])
#     SOCIALACCOUNT_PROVIDERS["facebook"]["INIT_PARAMS"] = {"cookie": True}

if not DEBUG:
    ACCOUNT_DEFAULT_HTTP_PROTOCOL = "https"

# Webpack Loader
# https://django-webpack-loader.readthedocs.io/en/latest/

WEBPACK_LOADER = {
    "DEFAULT": {
        "BUNDLE_DIR_NAME": "/frontend/",
        "STATS_FILE": str(FRONTEND_DIR / "webpack-output.json"),
    },
}

# CSS / JS / JSX files to SHA-256 Hash

CSS_HASH = hash_files(glob.glob(str(FRONTEND_DIR / "static/css/*.css")))

CODE_HASH = hash_files(glob.glob(str(FRONTEND_DIR / "src/components/*.js*")))

# Webpack entries

ENTRIES = get_webpack_entries(str(FRONTEND_DIR / "webpack.config.js"))

# Some some settings

if VERBOSE > 1 and DEBUG:
    print(colored_variables(BASE_DIR, CONFIG_DIR, FRONTEND_DIR, LOG_DIR, sep="\n"))
    if "database" in user_settings:
        print(colored_variables(user_settings["database"]["user"], user_settings["database"]["pass"], sep="\n"))
    print(colored_variables(CSS_HASH, CODE_HASH, ENTRIES, sep="\n"))
    print(colored_variables(CHANNEL_LAYERS))
