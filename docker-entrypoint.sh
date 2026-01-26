#!/bin/bash
set -e

echo "Waiting for database..."
while ! nc -z db 5432; do
  sleep 0.1
done
echo "Database is ready!"

echo "Running migrations..."
uv run python manage.py migrate --shared

echo "Starting server..."
exec "$@"

