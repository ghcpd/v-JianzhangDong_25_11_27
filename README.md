# inputs.py Security Audit and Repair

Overview
--------
This repository contains the original vulnerable `inputs.py` (moved to `input_backup.py`) and a repaired `inputs.py` with fixes applied.

Files Generated
---------------
- `input_backup.py`: The original version of the app, saved before edits.
- `inputs.py`: The repaired, secure version of the application.
- `report.json`: Structured vulnerability report describing issues and fixes.
- `requirements.txt`: Python dependencies used by the test harness.
- `Dockerfile`: Builds a container image that runs `inputs.py`.
- `setup.sh`: Script to set up a virtual environment and create `user.db` for tests.
- `run_test.sh`: Linux/macOS script to launch tests and write logs.
- `run_test.bat`: Windows batch script to run tests and write logs.
- `auto_test.py`: Detects environment (Windows/Linux/Docker) and runs the correct test script; logs to `logs/test_run.log` with timestamp and final status.
- `tests/test_suite.py`: Python test harness that performs a set of security tests verifying the fixes.

Security Tests
--------------
The test suite detects the most severe vulnerabilities previously present:
- Unsafe `eval` usage
- Command injection via `os.system`
- SSRF via unvalidated `requests.get`
- SQL injection via concatenated SQL queries

The tests are designed such that the original (vulnerable) `inputs.py` would **fail** the tests and the repaired `inputs.py` should **pass**.

Setup and Usage
1. Linux/macOS (recommended):

```bash
./setup.sh
# Run tests and log to logs/test_run.log
./run_test.sh
```

2. Windows:

```powershell
powershell -Command "./setup.sh" # or manually create venv and run
run_test.bat
```

3. Docker

```bash
docker build -t inputs-app .
docker run --rm inputs-app
```

4. Automatic run

```bash
python auto_test.py
```

5. Compare `input_backup.py` vs `inputs.py` automatically

```bash
# This script copies `input_backup.py` to `inputs.py`, runs the test suite, then restores
# It also runs the patched app `inputs.py` to compare results.
python compare_versions.py
```

You can also run the non-logging, console-output comparison for easier debugging:

```bash
python compare_versions_run.py
```

Interpreter Setup
If you use the setup script, it installs dependencies from `requirements.txt` and creates a sample `user.db`.
Alternatively, set environment variables for secrets instead of having them hardcoded:

```bash
export THIRD_PARTY_API_KEY=your_api_key
export DB_PASSWORD=your_db_password
export JWT_SECRET=your_jwt_secret
```

Interpreting Logs
-----------------
Test logs are written to `logs/test_run.log` and include timestamps and final status lines such as `TEST PASSED` or `TEST FAILED`.

Notes & Recommendations
-----------------------
- Never store secrets in source code; use environment variables and secure secrets management.
- Use parameterized queries for all database access.
- Validate and sanitize all user input and restrict external resource fetches.
- Avoid `eval` in favor of safe deserialization.
- Do not run Flask `debug=True` in production; always set via environment variables.

Contact
-------
If you need further assistance improving tests or hardening the app for deployment, open an issue or request a follow-up.
