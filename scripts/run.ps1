# Run the development server (Windows PowerShell)
$ErrorActionPreference = "Stop"

if (Test-Path .venv\Scripts\Activate.ps1) {
    & .venv\Scripts\Activate.ps1
} else {
    Write-Host "Run setup.ps1 first"
    exit 1
}

$host_addr = if ($env:HOST) { $env:HOST } else { "0.0.0.0" }
$port = if ($env:PORT) { $env:PORT } else { "8000" }

uvicorn app.main:app --reload --host $host_addr --port $port
