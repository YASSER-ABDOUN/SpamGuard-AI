#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
test -f frontend/dist/index.html || { echo "Run sh setup.sh first"; exit 1; }
exec .venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --no-access-log
