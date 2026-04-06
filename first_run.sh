#!/bin/bash

# Use this script to run the RadarHub services for the first time. It will create the necessary database and run the migrations.
# This script should be run from the root of the project.

docker exec radarhub-frontend-1 bash -c "python manage.py makemigrations; python manage.py makemigrations frontend; python manage.py migrate --noinput"
