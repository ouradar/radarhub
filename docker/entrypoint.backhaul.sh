#!/usr/bin/env bash

cd /app

python manage.py runworker backhaul
