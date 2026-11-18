#!/usr/bin/env bash
# Render build script — runs on every deploy

set -o errexit

pip install -r requirements.txt

python manage.py collectstatic --noinput

python manage.py migrate

# Load all local data (users, lessons, languages, etc.) if DB is empty
python manage.py load_initial_data

# If no users were loaded from fixture, create a superuser from env vars as fallback
python manage.py create_superuser_if_none
