#!/usr/bin/env bash
set -e

cd /www/wwwroot/watchpay.cc/backend

# Activate virtual environment if present
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
fi

# Run migrations against MySQL & collect Django static files
python manage.py migrate --noinput
python manage.py collectstatic --noinput

# Start Gunicorn bound to localhost:8000 (proxied by aaPanel Nginx)
exec gunicorn paynex.wsgi:application \
    --bind 127.0.0.1:8000 \
    --workers 3 \
    --timeout 60 \
    --access-logfile /www/wwwlogs/watchpay_access.log \
    --error-logfile /www/wwwlogs/watchpay_error.log
