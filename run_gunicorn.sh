#!/bin/bash

# Enhanced Gunicorn startup script for IvyBears Django Application
# This script kills any existing process on port 8888 and starts fresh

set -e  # Exit on any error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PORT=8888
WORKERS=3
TIMEOUT=120
APP_MODULE="ivybears.wsgi:application"
PROJECT_DIR="$(pwd)"
PID_FILE="$PROJECT_DIR/gunicorn.pid"
LOG_FILE="$PROJECT_DIR/gunicorn.log"
ERROR_LOG="$PROJECT_DIR/gunicorn_error.log"

echo -e "${BLUE}Starting IvyBears Django Application with Gunicorn...${NC}"

# Change to project directory
cd "$PROJECT_DIR"
echo -e "${GREEN}Changed to directory: $PROJECT_DIR${NC}"

# Kill any existing process on port 8888
echo -e "${YELLOW}Checking for existing processes on port $PORT...${NC}"
EXISTING_PID=$(lsof -ti:$PORT || true)
if [ ! -z "$EXISTING_PID" ]; then
    echo -e "${RED}Found process $EXISTING_PID running on port $PORT. Killing it...${NC}"
    kill -9 $EXISTING_PID || true
    sleep 2
    echo -e "${GREEN}Process killed successfully.${NC}"
else
    echo -e "${GREEN}No existing process found on port $PORT.${NC}"
fi

# Remove old PID file if it exists
if [ -f "$PID_FILE" ]; then
    echo -e "${YELLOW}Removing old PID file...${NC}"
    rm -f "$PID_FILE"
fi

# Activate virtual environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
source venv/bin/activate

# Start Gunicorn server
echo -e "${YELLOW}Starting Gunicorn server...${NC}"
echo -e "${BLUE}Configuration:${NC}"
echo -e "  - Bind address: 0.0.0.0:$PORT"
echo -e "  - Workers: $WORKERS"
echo -e "  - Worker class: sync"
echo -e "  - Timeout: $TIMEOUT seconds"
echo -e "  - PID file: $PID_FILE"
echo -e "  - Log file: $LOG_FILE"
echo -e "  - Error log: $ERROR_LOG"
echo ""

# Start Gunicorn in background
gunicorn $APP_MODULE \
    --bind 127.0.0.1:$PORT \
    --workers $WORKERS \
    --worker-class sync \
    --timeout $TIMEOUT \
    --pid "$PID_FILE" \
    --access-logfile "$LOG_FILE" \
    --error-logfile "$ERROR_LOG" \
    --log-level info \
    --daemon

# Wait a moment and check if the server started successfully
sleep 3

if [ -f "$PID_FILE" ] && kill -0 $(cat "$PID_FILE") 2>/dev/null; then
    PID=$(cat "$PID_FILE")
    echo -e "${GREEN}✅ Gunicorn server started successfully!${NC}"
    echo -e "${GREEN}   PID: $PID${NC}"
    echo -e "${GREEN}   URL: http://0.0.0.0:$PORT${NC}"
    echo -e "${BLUE}   Logs: $LOG_FILE${NC}"
    echo -e "${BLUE}   Errors: $ERROR_LOG${NC}"
    echo ""
    echo -e "${YELLOW}To stop the server, run: ./stop_gunicorn.sh${NC}"
else
    echo -e "${RED}❌ Failed to start Gunicorn server!${NC}"
    echo -e "${RED}Check the error log: $ERROR_LOG${NC}"
    exit 1
fi