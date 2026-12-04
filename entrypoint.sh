#!/bin/sh
set -e

echo "[entrypoint] ожидание PostgreSQL..."
python - <<'PY'
import os, time
import psycopg

dsn = (
    f"host={os.environ.get('POSTGRES_HOST', 'db')} "
    f"port={os.environ.get('POSTGRES_PORT', '5432')} "
    f"dbname={os.environ.get('POSTGRES_DB', 'minzdrav')} "
    f"user={os.environ.get('POSTGRES_USER', 'minzdrav')} "
    f"password={os.environ.get('POSTGRES_PASSWORD', '')}"
)
for attempt in range(1, 61):
    try:
        with psycopg.connect(dsn, connect_timeout=3):
            print("[entrypoint] база готова")
            break
    except Exception as exc:
        print(f"[entrypoint] попытка {attempt}: {exc}")
        time.sleep(2)
else:
    raise SystemExit("[entrypoint] не удалось подключиться к базе")
PY

echo "[entrypoint] миграции..."
python manage.py migrate --noinput

echo "[entrypoint] статика..."
python manage.py collectstatic --noinput --clear

echo "[entrypoint] суперпользователь..."
python manage.py ensure_superuser || echo "[entrypoint] ensure_superuser пропущен"

echo "[entrypoint] служебные страницы..."
python manage.py bootstrap_site || echo "[entrypoint] bootstrap пропущен"

echo "[entrypoint] запуск: $*"
exec "$@"
