#!/bin/sh
set -e

echo "Waiting for database and applying migrations..."
alembic_ok=0
for i in $(seq 1 30); do
  if alembic upgrade head; then
    alembic_ok=1
    break
  fi
  echo "Migration attempt $i failed, retrying in 2s..."
  sleep 2
done

if [ "$alembic_ok" -eq 0 ]; then
  echo "ERROR: could not apply database migrations"
  exit 1
fi

echo "Starting API server..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --no-access-log
