#!/usr/bin/env bash
# Run the development server (Linux/macOS)
set -euo pipefail

source .venv/bin/activate 2>/dev/null || { echo "Run setup.sh first"; exit 1; }
uvicorn app.main:app --reload --host "${HOST:-0.0.0.0}" --port "${PORT:-8000}"
