#!/usr/bin/env bash
set -e

echo "Waiting for Postgres..."
python - <<'PY'
import time, os, sys
import psycopg2
dsn = os.environ.get("DATABASE_SYNC")
for i in range(120):
    try:
        conn = psycopg2.connect(dsn)
        conn.close()
        print("Postgres is up")
        sys.exit(0)
    except Exception as e:
        print("Waiting Postgres...", e)
        time.sleep(1)
print("Postgres not available")
sys.exit(1)
PY

if [ "${RUN_MIGRATIONS:-1}" = "1" ]; then
  echo "Run migrations"
  alembic upgrade head
else
  echo "Skip migrations (RUN_MIGRATIONS=${RUN_MIGRATIONS})"
fi

# сиды не критичны, не валим контейнер если уже всё есть
python /app/scripts/init_data.py || true
