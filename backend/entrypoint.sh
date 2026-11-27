#!/bin/sh
set -e

echo "Esperando a que PostgreSQL esté disponible..."
python - <<'PY'
import os
import sys
import time
import psycopg2

host = os.environ.get("DB_HOST", "db-portafolio")
port = int(os.environ.get("DB_PORT", "5432"))
dbname = os.environ.get("POSTGRES_DB", "portafolio")
user = os.environ.get("POSTGRES_USER", "postgres")
password = os.environ.get("POSTGRES_PASSWORD", "")

for attempt in range(1, 31):
    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=3,
        )
        conn.close()
        print("PostgreSQL está listo.")
        sys.exit(0)
    except Exception as exc:
        print(f"Intento {attempt}/30: PostgreSQL no disponible aún ({exc}). Reintentando en 1s...")
        time.sleep(1)

print("Error: No se pudo conectar a PostgreSQL después de 30 segundos.", file=sys.stderr)
sys.exit(1)
PY

echo "Aplicando migraciones de base de datos..."
python manage.py migrate --noinput

exec "$@"
