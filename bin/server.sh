#!/bin/bash

set -e

PORT=${PORT:-8080}
WORKERS=${WORKERS:-1}

echo "Starting Reportify MCP Server with Gunicorn... Port: $PORT Workers: $WORKERS"

exec gunicorn app.web:app --bind 0.0.0.0:$PORT --workers $WORKERS -k uvicorn.workers.UvicornWorker
