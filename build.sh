#!/usr/bin/env bash
# Build script for Render / any PaaS: installs deps, collects static files,
# applies migrations and loads demo data (idempotent).
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py makemigrations --no-input
python manage.py migrate --no-input
python manage.py seed_demo
