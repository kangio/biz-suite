#!/bin/sh
set -eu

mkdir -p /app/data /app/data/backups /app/data/media /app/data/logs

python backend/manage.py migrate
python backend/manage.py collectstatic --noinput

exec waitress-serve --listen=0.0.0.0:8000 config.wsgi:application
