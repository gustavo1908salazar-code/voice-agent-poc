#!/usr/bin/env bash
set -euo pipefail

# Usa el $APP_MODULE o cae a un default fácil de ver en logs
APP_MODULE="${APP_MODULE:-src.utils.main:app}"
PORT="${PORT:-8080}"

echo "Starting Uvicorn with APP_MODULE=${APP_MODULE} on PORT=${PORT}"
exec uvicorn "${APP_MODULE}" --host 0.0.0.0 --port "${PORT}"
