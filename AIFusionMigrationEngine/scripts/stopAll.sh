#!/bin/bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="$(dirname "$SCRIPT_DIR")/logs"
PID_FILE="$LOG_DIR/api.pid"
if [[ -f "$PID_FILE" ]]; then
  PID=$(cat "$PID_FILE")
  kill "$PID" 2>/dev/null && echo "Stopped AIFusionMigrationEngine (PID $PID)" || echo "Process not running"
  rm -f "$PID_FILE"
else
  echo "No PID file found — trying pkill"
  pkill -f "aifusionmigrationengine.api" 2>/dev/null && echo "Stopped" || echo "Not running"
fi