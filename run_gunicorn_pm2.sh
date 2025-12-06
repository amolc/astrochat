#!/bin/bash

# PM2-compatible Gunicorn startup script for IvyBears Django Application
# This script is designed to run with PM2 (no daemon mode)

# set -e  # Exit on any error - commented out for PM2 compatibility

# Configuration
PORT=8888
WORKERS=3
TIMEOUT=120
APP_MODULE="ivybears.wsgi:application"
PROJECT_DIR="$(pwd)"
LOG_FILE="$PROJECT_DIR/gunicorn.log"
ERROR_LOG="$PROJECT_DIR/gunicorn_error.log"

# Change to project directory
cd "$PROJECT_DIR"

# Kill any existing process on port 8888 (cleanup)
EXISTING_PID=$(lsof -ti:$PORT 2>/dev/null || true)
if [ ! -z "$EXISTING_PID" ]; then
    kill -9 $EXISTING_PID 2>/dev/null || true
    sleep 2
fi

# Activate virtual environment
source venv/bin/activate

# Start Gunicorn server (foreground mode for PM2)
exec gunicorn $APP_MODULE \
    --bind 127.0.0.1:$PORT \
    --workers $WORKERS \
    --worker-class sync \
    --timeout $TIMEOUT \
    --access-logfile "$LOG_FILE" \
    --error-logfile "$ERROR_LOG" \
    --log-level info