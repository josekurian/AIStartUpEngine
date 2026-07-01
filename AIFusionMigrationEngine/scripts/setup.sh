#!/bin/bash
# Setup AIFusionMigrationEngine
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "=== AIFusionMigrationEngine Setup ==="
cd "$PROJECT_DIR"

# Virtual environment
if [[ ! -d ".venv" ]]; then
  echo "Creating virtual environment..."
  python3 -m venv .venv
fi
source .venv/bin/activate

# Install
echo "Installing dependencies..."
pip install -e ".[dev]" --quiet

# Environment
if [[ ! -f ".env" ]]; then
  cp .env.sample .env
  echo "⚠  Created .env from sample — update with your credentials"
fi

# Directories
mkdir -p logs artifacts/{assessments,mappings,migration_plans,cutover_checklists,validation_reports}
chmod +x scripts/*.sh

echo
echo "✓ Setup complete!"
echo
echo "Quick start:"
echo "  source .venv/bin/activate"
echo "  bash scripts/startAll.sh"
echo "  open http://localhost:8120"