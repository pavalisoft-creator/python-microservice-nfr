# Setup script for Windows (PowerShell)
$ErrorActionPreference = "Stop"

Write-Host "Creating virtual environment..."
python -m venv .venv
& .venv\Scripts\Activate.ps1

Write-Host "Installing dependencies..."
pip install -r requirements-dev.txt

Write-Host "Copying example env..."
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
}

Write-Host "Running lint..."
ruff check app/ tests/

Write-Host "Running tests..."
python -m pytest tests/ -v

Write-Host ""
Write-Host "Setup complete! Activate the venv with: .venv\Scripts\Activate.ps1"
Write-Host "Run the server with: uvicorn app.main:app --reload"
