#!/usr/bin/env bash
set -euo pipefail
echo "=== Setup Environment: Kit Kajian Revamped ==="

if ! command -v python3 >/dev/null 2>&1; then
  echo "[ERROR] python3 not found. Please install Python 3.10+."
  exit 1
fi

python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt

echo ""
echo "Running readiness check..."
python3 scripts/setup_check.py
