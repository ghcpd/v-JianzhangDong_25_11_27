#!/usr/bin/env bash
set -euo pipefail

# Run static checks for the repository
python3 static_checks.py

echo "run_test.sh completed successfully"
