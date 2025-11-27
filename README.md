# Secure Audit for `inputs.py`

## Overview
| File | Purpose |
|------|---------|
| `inputs.py` | Secured Flask app with parameterized SQL, SSRF guards, safe backups, and JSON-only config parsing |
| `inputs_secure.py` | Reference copy of the secured `inputs.py` |
| `input_backup.py` | Original vulnerable file (for comparison/testing) |
| `report.json` | Structured vulnerability report with fixes |
| `requirements.txt` | Python dependencies |
| `Dockerfile` | Container image to run tests |
| `setup.sh` | Linux/macOS: create venv & install deps |
| `run_test.sh` | Linux/macOS: run pytest; supports `USE_ORIGINAL=true` to test original vulnerabilities |
| `run_test.bat` | Windows: run pytest; supports `USE_ORIGINAL=true` |
| `auto_test.py` | Auto-detect OS/Docker, run appropriate test script, and log output |
| `logs/test_run.log` | Test run logs with timestamps and final status |
| `tests/test_inputs.py` | Pytest suite asserting security controls |

---

## Setup
### Linux/macOS
```bash
chmod +x setup.sh run_test.sh
./setup.sh
source .venv/bin/activate  # when needed
```

### Windows (PowerShell or CMD)
```bat
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### Docker
```bash
docker build -t inputs-secure .
docker run --rm inputs-secure
```

---

## Running Tests
### Linux/macOS
```bash
./run_test.sh          # tests secured inputs.py
USE_ORIGINAL=true ./run_test.sh  # expected to FAIL (original vulnerabilities)
```

### Windows
```bat
run_test.bat
set USE_ORIGINAL=true && run_test.bat  REM expected to FAIL (original)
```

---

## Auto Test Runner
```bash
python auto_test.py
```
- Detects Windows vs. Linux/macOS (and Docker) and runs the correct script.
- Streams output to console and appends to `logs/test_run.log`.
- Appends a final status line: `TEST PASSED` or `TEST FAILED`.

---

## Logs
- Location: `logs/test_run.log`
- Each run is timestamped (UTC) and records environment info and full test output.
- The final line indicates overall status:
  - `TEST PASSED` — all checks succeeded on the secured code.
  - `TEST FAILED` — one or more checks failed (e.g., when using `USE_ORIGINAL=true`).

---

## Notes
- Secrets are read from environment variables: `THIRD_PARTY_API_KEY`, `DB_PASSWORD`, `JWT_SECRET`.
- Database path configurable via `DATABASE_PATH` (defaults to `user.db`).
- `FLASK_DEBUG` controls debug mode; defaults to `false`.
