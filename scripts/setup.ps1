$ErrorActionPreference = "Stop"
Write-Host "=== Setup Environment: Kit Kajian Revamped ===" -ForegroundColor Cyan

$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) {
    Write-Host "[ERROR] Python 3.10+ not found. Install from https://www.python.org/downloads/ first." -ForegroundColor Red
    exit 1
}

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

Write-Host "`nRunning readiness check..." -ForegroundColor Cyan
python scripts/setup_check.py
