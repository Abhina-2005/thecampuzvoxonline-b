#!/bin/sh
set -e

if [ -n "$DATABASE_URL" ]; then
  echo "Waiting for PostgreSQL..."
  python - <<'PY'
import os, time, urllib.parse, socket
url = urllib.parse.urlparse(os.environ["DATABASE_URL"])
host = url.hostname or "postgres"
port = url.port or 5432
for _ in range(30):
    try:
        with socket.create_connection((host, port), timeout=2):
            break
    except OSError:
        time.sleep(1)
else:
    raise SystemExit("PostgreSQL did not become ready in time")
PY
fi

python manage.py migrate --noinput
python manage.py collectstatic --noinput

exec "$@"
