#!/bin/bash

# IvyBears Django Application - Gunicorn Stop Script
# This script stops the Django application running with Gunicorn

set -e  # Exit on any error

# Configuration
DJANGO_DIR="$(pwd)"
PIDFILE="$DJANGO_DIR/gunicorn.pid"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}Stopping IvyBears Django Application (Gunicorn)...${NC}"

# Change to Django project directory
cd "$DJANGO_DIR"

# Check if PID file exists
if [ ! -f "$PIDFILE" ]; then
    echo -e "${RED}Error: PID file not found at $PIDFILE${NC}"
    echo "Gunicorn may not be running or was started without a PID file."
    
    # Try to find Gunicorn processes
    echo -e "${YELLOW}Searching for running Gunicorn processes...${NC}"
    PIDS=$(pgrep -f "gunicorn.*ivybears.wsgi" || true)
    
    if [ -n "$PIDS" ]; then
        echo -e "${YELLOW}Found Gunicorn processes with PIDs: $PIDS${NC}"
        echo "You can manually stop them with: kill $PIDS"
    else
        echo -e "${GREEN}No Gunicorn processes found running.${NC}"
    fi
    exit 1
fi

# Read PID from file
PID=$(cat "$PIDFILE")
echo -e "${YELLOW}Found PID: $PID${NC}"

# Check if process is actually running
if ! ps -p $PID > /dev/null 2>&1; then
    echo -e "${YELLOW}Warning: Process with PID $PID is not running${NC}"
    echo -e "${YELLOW}Removing stale PID file...${NC}"
    rm -f "$PIDFILE"
    echo -e "${GREEN}Cleanup completed.${NC}"
    exit 0
fi

# Graceful shutdown (SIGTERM)
echo -e "${YELLOW}Sending SIGTERM to Gunicorn master process (PID: $PID)...${NC}"
kill -TERM $PID

# Wait for graceful shutdown
echo -e "${YELLOW}Waiting for graceful shutdown...${NC}"
for i in {1..10}; do
    if ! ps -p $PID > /dev/null 2>&1; then
        echo -e "${GREEN}Gunicorn stopped gracefully.${NC}"
        rm -f "$PIDFILE"
        echo -e "${GREEN}PID file removed.${NC}"
        exit 0
    fi
    echo -n "."
    sleep 1
done

echo ""
echo -e "${YELLOW}Graceful shutdown timed out. Sending SIGKILL...${NC}"
kill -KILL $PID

# Final check
if ! ps -p $PID > /dev/null 2>&1; then
    echo -e "${GREEN}Gunicorn stopped forcefully.${NC}"
    rm -f "$PIDFILE"
    echo -e "${GREEN}PID file removed.${NC}"
else
    echo -e "${RED}Error: Failed to stop Gunicorn process.${NC}"
    exit 1
fi

echo -e "${GREEN}IvyBears Django Application stopped successfully!${NC}"