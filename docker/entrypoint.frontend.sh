#!/usr/bin/env bash

cd /app

echo -e "\033[38;5;208mDJANGO_INIT = $DJANGO_INIT\033[0m"
echo -e "\033[38;5;208mDJANGO_DEBUG = $DJANGO_DEBUG\033[0m"

# Do makemigrations in INIT mode as there is no database
shopt -s nocasematch
if [ "${DJANGO_INIT}" == "true" ]; then
    python manage.py makemigrations
    python manage.py makemigrations frontend
    python manage.py migrate --noinput
fi

# python -m daphne -b 0.0.0.0 -p 8000 radarhub.asgi:application
python manage.py runserver 0.0.0.0:8000
