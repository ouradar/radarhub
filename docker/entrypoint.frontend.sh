#!/usr/bin/env bash

cd /app

echo -e "\033[38;5;208mDJANGO_DEBUG = $DJANGO_DEBUG\033[0m"

# Always makemigrations in DEBUG mode as there is no database
if [ "${DJANGO_DEBUG}" == "true" ]; then
    python manage.py makemigrations
    python manage.py makemigrations frontend
fi
python manage.py migrate --noinput

# python -m daphne -b 0.0.0.0 -p 8000 radarhub.asgi:application
python manage.py runserver 0.0.0.0:8000
