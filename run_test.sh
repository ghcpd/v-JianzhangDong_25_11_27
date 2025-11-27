#!/usr/bin/env bash
set -euo pipefail

LOGS_DIR=logs
mkdir -p "$LOGS_DIR"
LOGFILE="$LOGS_DIR/test_run.log"

python -m pip install -r requirements.txt > "$LOGFILE" 2>&1 || true
python tests/test_suite.py >> "$LOGFILE" 2>&1
EXIT_CODE=$?
if [ $EXIT_CODE -eq 0 ]; then
  echo "TEST PASSED" | tee -a "$LOGFILE"
else
  echo "TEST FAILED" | tee -a "$LOGFILE"
fi
exit $EXIT_CODE
