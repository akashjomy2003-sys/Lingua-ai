#!/usr/bin/env bash
# Render build script — runs on every deploy

set -o errexit

pip install -r requirements.txt

python manage.py collectstatic --noinput

python manage.py migrate

# Create superuser from env vars if one doesn't exist yet (free plan - no shell access)
python manage.py create_superuser_if_none
