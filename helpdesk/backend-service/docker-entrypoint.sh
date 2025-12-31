#!/bin/bash
set -e

echo "Waiting for database..."
while ! nc -z postgres 5432; do
  sleep 0.1
done
echo "Database is ready!"

# Run migrations
echo "Running database migrations..."
alembic upgrade head

# Seed default data
echo "Seeding default categories..."
python scripts/seed_categories.py

# Start application
echo "Starting application..."
exec "$@"
