#!/usr/bin/env bash
set -e

TEST_FILE=${1:-inputs.py}
mkdir -p logs
export PYTHONIOENCODING=utf-8
export PYTHONUTF8=1
python -X utf8 -u tests/test_input.py "$TEST_FILE" | tee logs/test_run.log
# Sanitize logs to remove any accidental invalid bytes or non-printable chars
python clean_log.py --strip-non-ascii
exit ${PIPESTATUS[0]}
