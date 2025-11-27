#!/usr/bin/env bash
set -e

# Run test for the repaired file and the backup file and append both outputs to the log
TESTS=("inputs.py" "input_backup.py")

mkdir -p logs
export PYTHONIOENCODING=utf-8
export PYTHONUTF8=1

# Reset log
: > logs/test_run.log

for t in "${TESTS[@]}"; do
  echo "==== TEST START: $t ====" | tee -a logs/test_run.log
  # Run the test and append
  python -X utf8 -u tests/test_input.py "$t" | tee -a logs/test_run.log
  echo "==== TEST END: $t ====" | tee -a logs/test_run.log
  echo "" | tee -a logs/test_run.log
done

# Sanitize logs to remove any accidental invalid bytes or non-printable chars
python clean_log.py --strip-non-ascii

exit 0
