#!/bin/bash
# Start AIFusionMigrationEngine
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
PORT="${MIGRATION_PORT:-8120}"
LOG_DIR="$PROJECT_DIR/logs"
mkdir -p "$LOG_DIR"

echo "Starting AIFusionMigrationEngine on port $PORT ..."
cd "$PROJECT_DIR"
source .venv/bin/activate 2>/dev/null || true
nohup python -m uvicorn aifusionmigrationengine.api:app \
  --host 0.0.0.0 --port "$PORT" --reload \
  > "$LOG_DIR/api.log" 2>&1 &
echo $! > "$LOG_DIR/api.pid"
sleep 2
echo "✓ AIFusionMigrationEngine running → http://localhost:$PORT"
echo "  API docs → http://localhost:$PORT/docs"