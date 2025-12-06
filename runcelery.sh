#!/usr/bin/env bash

mydir=$(dirname "$0")

echo "🔍 Stopping old Celery workers..."
ps -ef | grep "celery -A ivybears worker" | grep -v grep | grep -v runcelery | awk '{print $2}' | xargs -r kill -9

echo "✅ Old workers killed."

echo "📦 Starting Celery worker..."
celery -A ivybears worker --loglevel=info
