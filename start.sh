#!/usr/bin/env sh
set -eu
python manage.py migrate --noinput
exec gunicorn lightexcargo.wsgi:application --bind 0.0.0.0:${PORT:-8000}
