#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

if [[ ! -d ".venv" ]]; then
  echo "Creating virtual environment..."
  python3 -m venv .venv
fi

source .venv/bin/activate

STAMP_FILE=".venv/.requirements_installed"
if [[ ! -f "$STAMP_FILE" || requirements.txt -nt "$STAMP_FILE" ]]; then
  echo "Installing dependencies..."
  pip install -r requirements.txt
  touch "$STAMP_FILE"
fi

echo "Starting Instagram Analytics web server..."
echo "Open http://localhost:5050 in your browser"
echo "Press Ctrl+C to stop the server"
python app.py