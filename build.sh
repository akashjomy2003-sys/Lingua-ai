#!/usr/bin/env bash
# Exit on error
set -o errexit

# Install dependencies
pip install -r requirements.txt

# Collect static files
python manage.py collectstatic --no-input

# Run database migrations on Render's PostgreSQL database
python manage.py migrate

# Load your local data dump into Render's PostgreSQL database
python manage.py loaddata data_dump.json