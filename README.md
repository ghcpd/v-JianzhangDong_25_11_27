# Security Audit and Repair for inputs.py

Overview
--------
This repository contains a security audit, a repaired version of `inputs.py` (original backed up as `input_backup.py`), automated tests, and environment scripts.

Files generated
---------------
- `input_backup.py`: Backup of the original, vulnerable file.
- `inputs.py`: Secured and repaired version of the original script.
- `report.json`: Structured report listing vulnerabilities and fixes.
- `tests/test_input.py`: Automated checks that detect insecure patterns.
- `run_test.sh`: Linux/macOS test runner (default tests `inputs.py`).
- `run_test.bat`: Windows test runner (default tests `inputs.py`).
- `auto_test.py`: Detects environment and executes the appropriate test runner; logs to `logs/test_run.log`.
- `setup.sh`: Convenience setup script for Linux/macOS; creates a virtual environment and runs tests.
- `requirements.txt`: Python dependencies for the project.
- `Dockerfile`: Dockerfile to reproduce environment and run tests.

Setup
-----
1. Install Python 3.10+.
2. (Linux/macOS) Run `./setup.sh` to create a virtualenv and install dependencies.
3. (Windows) Run `python -m venv .venv` then `venv\Scripts\activate` and `pip install -r requirements.txt`.
4. Optionally run with Docker: `docker build -t inputs-audit . && docker run --rm inputs-audit`.

Running tests
-------------
- Linux/macOS: `./run_test.sh` (defaults to `inputs.py`).
- Windows: `run_test.bat` (defaults to `inputs.py`).
- To test the original vulnerable file: pass `input_backup.py` as the argument (e.g., `./run_test.sh input_backup.py`). That should fail.

Automated testing
-----------------
- `auto_test.py` detects the environment and runs the proper test runner. It saves logs in `logs/test_run.log` and appends a final `TEST PASSED` or `TEST FAILED` line.

Logs
----
- Test output is saved in `logs/test_run.log` with timestamps. Look for the final line: `TEST PASSED` or `TEST FAILED`.

Notes
-----
- The repaired `inputs.py` does not contain hardcoded secrets, uses parameterized SQL queries, avoids `eval()` and `os.system` with user input, validates user input and URLs, and uses secure defaults for Flask's debug flag.
- The test suite performs heuristic checks but is not a formal security audit. Additional security controls (WAF, secrets manager, RASP, etc.) are recommended.

Logging & Encoding
------------------
- Because cross-platform terminals and system messages can contain characters in different encodings (or system locales), this repository enforces UTF-8 output from Python and sanitizes logs after test runs.
- The test runners (`run_test.sh`, `run_test.bat`) set Python to UTF-8 mode and call `clean_log.py --strip-non-ascii` to remove non-ASCII characters, keeping logs readable across environments.
- On Windows PowerShell, you may choose to set your console to UTF-8 with: `chcp 65001`.
- If you prefer to preserve Unicode content in logs, remove `--strip-non-ascii` from the `clean_log.py` invocation in the run scripts to keep UTF-8 characters intact.

Troubleshooting
---------------
- If you see unreadable / garbled characters in `logs/test_run.log`, re-run tests after forcing UTF-8 and sanitization:
  - Linux/macOS: `PYTHONUTF8=1 ./run_test.sh inputs.py`
  - Windows (PowerShell): `chcp 65001; run_test.bat inputs.py`
  - Or: `python clean_log.py --strip-non-ascii`
