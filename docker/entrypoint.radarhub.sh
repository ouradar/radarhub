#!/usr/bin/env bash

cd /app

python manage.py makemigrations
python manage.py migrate --noinput

# python -m daphne -b 0.0.0.0 -p 8000 radarhub.asgi:application
python manage.py runserver 0.0.0.0:8000
