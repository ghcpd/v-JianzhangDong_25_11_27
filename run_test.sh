#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

USE_ORIGINAL="${USE_ORIGINAL:-false}"

tmp_backup="inputs_secure.tmp"

if [[ "$USE_ORIGINAL" == "true" ]]; then
  echo "[run_test] Using original input_backup.py for tests" >&2
  cp inputs.py "$tmp_backup"
  cp input_backup.py inputs.py
fi

# If vulnerable patterns are present in inputs.py, fail fast
python - <<'PY'
from pathlib import Path
patterns = [
  "os.system(",
  "eval(",
  "debug=True",
  "sk_live_",
  "password123",
  "my_jwt_secret_key",
  "SELECT id, name, email FROM users WHERE name = '{username}'",
]
text = Path("inputs.py").read_text()
offenders = [p for p in patterns if p in text]
if offenders:
  print(f"[run_test] Vulnerable patterns detected in inputs.py: {offenders}")
  exit(1)
PY

python -m pytest -q
STATUS=$?

if [[ "$USE_ORIGINAL" == "true" ]]; then
  if [[ -f "$tmp_backup" ]]; then
    mv "$tmp_backup" inputs.py
  fi
fi

exit $STATUS
