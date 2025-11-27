# Security Audit & Hardened Version of inputs.py

Overview:
- This repository contains a security-hardened version of `inputs.py` (secure replacements in `inputs.py`).
- Original file was backed up to `input_backup.py` before modifications.
- Static checks are provided to ensure the original insecure patterns fail tests while the hardened file passes.

Files and purpose:
- `inputs.py` - Secure, updated application code with no hardcoded secrets, input validation, parameterized queries, safer remote fetch handling, and no use of `eval` or `os.system`.
- `input_backup.py` - Original copy of `inputs.py` before changes.
- `static_checks.py` - Static code analysis checks for common insecure patterns (hardcoded secrets, eval, os.system tar usage, SQL injection patterns, requests.get without timeout, Flask debug mode).
- `auto_test.py` - Detects environment (Windows/Linux/macOS) and runs platform-appropriate tests; outputs logs to `logs/test_run.log`.
- `run_test.sh` - Linux/macOS shell test runner that executes `static_checks.py` and returns non-zero exit on failure.
- `run_test.bat` - Windows batch script to run `static_checks.py`.
- `setup.sh` - Setup script for Linux/macOS to create a venv and install requirements.
- `requirements.txt` - Python dependencies for running checks and the application.
- `Dockerfile` - Docker image that runs `run_test.sh` inside a container.
- `report.json` - Detailed vulnerability report and fixes.

Setup & Test (Linux/macOS):
1. Create a virtual environment and install dependencies:
   ./setup.sh

2. Manually run tests:
   ./run_test.sh

3. Use `auto_test.py` to automatically detect OS and run tests:
   python3 auto_test.py

Setup & Test (Windows):
1. Install Python and dependencies (pip install -r requirements.txt).
2. Run tests via:
   run_test.bat

Using Docker:
1. Build image:
   docker build -t inputs-test .
2. Run container (it will run `run_test.sh`):
   docker run --rm inputs-test

Logs:
- All test logs are saved at `logs/test_run.log` by `auto_test.py` when used.

Interpreting tests:
- The `static_checks.py` script exits with code 1 on any detected issue (security check failures).
- `auto_test.py` logs a final line containing `TEST PASSED` or `TEST FAILED` in `logs/test_run.log`.

Notes:
- Secrets should be injected via environment variables in a secure manner; do not store secrets in repository.
- Additional security hardening (authentication, CSRF protection, access control) should be added depending on deployment context.
