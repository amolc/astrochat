#!/bin/bash

# IvyBears Django Application - Gunicorn Startup Script
# This script starts the Django application using Gunicorn WSGI server

set -e  # Exit on any error

# Configuration
APP_NAME="ivybears"
DJANGO_DIR="/home/ubuntu/ivybears-chatbot"
VENV_DIR="$DJANGO_DIR/venv"
WSGI_MODULE="ivybears.wsgi:application"
BIND_ADDRESS="127.0.0.1:8888"
WORKERS=3
WORKER_CLASS="sync"
TIMEOUT=120
KEEP_ALIVE=5
MAX_REQUESTS=1000
MAX_REQUESTS_JITTER=100
PIDFILE="$DJANGO_DIR/gunicorn.pid"
LOGFILE="$DJANGO_DIR/gunicorn.log"
ERRORLOGFILE="$DJANGO_DIR/gunicorn_error.log"
LOGLEVEL="info"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}Starting IvyBears Django Application with Gunicorn...${NC}"

# Check if virtual environment exists
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${RED}Error: Virtual environment not found at $VENV_DIR${NC}"
    echo "Please create a virtual environment first."
    exit 1
fi

# Change to Django project directory
cd "$DJANGO_DIR"
echo -e "${YELLOW}Changed to directory: $(pwd)${NC}"

# Activate virtual environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
source "$VENV_DIR/bin/activate"

# Check if Gunicorn is installed
if ! command -v gunicorn &> /dev/null; then
    echo -e "${RED}Error: Gunicorn is not installed in the virtual environment${NC}"
    echo "Please install it with: pip install gunicorn"
    exit 1
fi

# Check if another instance is running
if [ -f "$PIDFILE" ]; then
    PID=$(cat "$PIDFILE")
    if ps -p $PID > /dev/null 2>&1; then
        echo -e "${YELLOW}Warning: Gunicorn is already running with PID $PID${NC}"
        echo "To stop it, run: kill $PID"
        echo "Or use the stop script if available."
        exit 1
    else
        echo -e "${YELLOW}Removing stale PID file...${NC}"
        rm -f "$PIDFILE"
    fi
fi

# Run Django migrations (optional - uncomment if needed)
# echo -e "${YELLOW}Running Django migrations...${NC}"
# python manage.py migrate --noinput

# Collect static files (optional - uncomment if needed)
# echo -e "${YELLOW}Collecting static files...${NC}"
# python manage.py collectstatic --noinput

# Start Gunicorn
echo -e "${GREEN}Starting Gunicorn server...${NC}"
echo "Configuration:"
echo "  - Bind address: $BIND_ADDRESS"
echo "  - Workers: $WORKERS"
echo "  - Worker class: $WORKER_CLASS"
echo "  - Timeout: $TIMEOUT seconds"
echo "  - PID file: $PIDFILE"
echo "  - Log file: $LOGFILE"
echo "  - Error log: $ERRORLOGFILE"
echo ""

exec gunicorn \
    --bind="$BIND_ADDRESS" \
    --workers="$WORKERS" \
    --worker-class="$WORKER_CLASS" \
    --timeout="$TIMEOUT" \
    --keep-alive="$KEEP_ALIVE" \
    --max-requests="$MAX_REQUESTS" \
    --max-requests-jitter="$MAX_REQUESTS_JITTER" \
    --pid="$PIDFILE" \
    --access-logfile="$LOGFILE" \
    --error-logfile="$ERRORLOGFILE" \
    --log-level="$LOGLEVEL" \
    --capture-output \
    --enable-stdio-inheritance \
    "$WSGI_MODULE"

echo -e "${GREEN}Gunicorn server started successfully!${NC}"
echo -e "${GREEN}Application is running at: http://$BIND_ADDRESS${NC}"
echo -e "${YELLOW}To stop the server, use: kill \$(cat $PIDFILE)${NC}"