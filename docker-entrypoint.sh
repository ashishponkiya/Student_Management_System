#!/bin/sh
set -e

echo "Applying database migrations..."
python manage.py migrate --noinput

echo "Ensuring initial superuser (if configured via env vars)..."
python manage.py ensure_superuser

if [ "$RUN_SEED_DATA" = "true" ]; then
    echo "Seeding demo data..."
    python manage.py seed_demo_data
fi

exec "$@"
