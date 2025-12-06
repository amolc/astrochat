#!/bin/bash

# Simple Django runserver script for port 8888
# Checks if Django is running, stops it if necessary, and starts it


source venv/bin/activate

PORT=9999
MANAGE_PY="python3 manage.py"

echo "Django Server Manager - Port $PORT"
echo "=================================="

# Function to check if Django is running on the specified port
check_django_running() {
    local pid=$(lsof -ti:$PORT 2>/dev/null)
    if [ ! -z "$pid" ]; then
        echo "Django server found running on port $PORT (PID: $pid)"
        return 0
    else
        echo "No Django server running on port $PORT"
        return 1
    fi
}

# Function to stop Django server
stop_django() {
    echo "Stopping Django server on port $PORT..."
    local pid=$(lsof -ti:$PORT 2>/dev/null)
    if [ ! -z "$pid" ]; then
        kill -TERM $pid 2>/dev/null
        sleep 2
        # Force kill if still running
        if kill -0 $pid 2>/dev/null; then
            echo "Force killing Django server..."
            kill -KILL $pid 2>/dev/null
        fi
        echo "Django server stopped."
    fi
}

# Function to start Django server
start_django() {
    echo "Starting Django server on port $PORT..."
    $MANAGE_PY runserver 0.0.0.0:$PORT
}

# Main logic
echo "Checking Django server status..."

if check_django_running; then
    echo "Stopping existing Django server..."
    stop_django
    sleep 1
fi

echo "Starting Django development server..."
start_django