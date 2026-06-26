#!/usr/bin/env bash
# Setup script for Linux/macOS
set -euo pipefail

echo "Creating virtual environment..."
python3 -m venv .venv
source .venv/bin/activate

echo "Installing dependencies..."
pip install -r requirements-dev.txt

echo "Copying example env..."
[ -f .env ] || cp .env.example .env

echo "Running lint..."
ruff check app/ tests/

echo "Running tests..."
python -m pytest tests/ -v

echo ""
echo "Setup complete! Activate the venv with: source .venv/bin/activate"
echo "Run the server with: uvicorn app.main:app --reload"
