# Security Audit Report - inputs.py

## Overview

This project contains a comprehensive security audit and remediation of `inputs.py`, a Flask web application with multiple critical security vulnerabilities. The audit identified **9 vulnerabilities** (6 Critical, 1 High, 1 Medium, 1 Low), all of which have been fixed in the secure version.

## Generated Files

| File | Purpose |
|------|---------|
| `inputs.py` | **Secure version** - All vulnerabilities fixed |
| `input_backup.py` | **Vulnerable version** - Original file backup for testing |
| `report.json` | Detailed vulnerability report with all findings, severities, and fixes |
| `requirements.txt` | Python dependencies (Flask, requests) |
| `Dockerfile` | Docker container configuration for isolated testing |
| `setup.sh` | Linux/macOS environment setup script |
| `run_test.sh` | Linux/macOS test script that validates both versions |
| `run_test.bat` | Windows test script that validates both versions |
| `auto_test.py` | Automatic test runner with environment detection |
| `README.md` | This documentation file |
| `logs/test_run.log` | Test execution logs (created after running tests) |

## Vulnerabilities Fixed

### Critical Vulnerabilities (6)

1. **Hardcoded API Key** (Line 8)
   - Moved to environment variable `THIRD_PARTY_API_KEY`

2. **Hardcoded Database Password** (Line 10)
   - Moved to environment variable `DB_PASSWORD`

3. **Hardcoded JWT Secret** (Line 12)
   - Moved to environment variable `JWT_SECRET`

4. **SQL Injection** (Lines 18-19)
   - Implemented parameterized queries with `cursor.execute(query, (username,))`

5. **Command Injection** (Lines 32-33)
   - Replaced `os.system()` with `subprocess.run()` using list arguments
   - Added regex input validation

6. **Code Injection via eval()** (Lines 37-40)
   - Removed `eval()` completely
   - Only accept valid JSON with `json.loads()`

### High Severity (1)

7. **Server-Side Request Forgery (SSRF)** (Lines 26-27)
   - Added URL parsing and validation
   - Implemented domain whitelist via `ALLOWED_DOMAINS` environment variable
   - Added request timeout protection

### Medium Severity (1)

8. **Debug Mode Enabled** (Line 69)
   - Changed to `debug=False` and `host='127.0.0.1'`

### Low Severity (1)

9. **Missing Input Validation** (Multiple lines)
   - Added comprehensive input validation to all endpoints
   - Implemented proper error handling with HTTP status codes

## Environment Setup

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- For Linux/macOS: bash shell
- For Windows: PowerShell or Command Prompt
- For Docker: Docker installed and running

### Option 1: Linux/macOS Setup

1. **Run the setup script:**
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

2. **Activate the virtual environment:**
   ```bash
   source venv/bin/activate
   ```

3. **Set environment variables (if not already set by setup.sh):**
   ```bash
   export THIRD_PARTY_API_KEY="test_api_key_123"
   export DB_PASSWORD="test_password_456"
   export JWT_SECRET="test_jwt_secret_789"
   export ALLOWED_DOMAINS="example.com,api.example.com"
   ```

### Option 2: Windows Setup

1. **Create virtual environment:**
   ```powershell
   python -m venv venv
   ```

2. **Activate virtual environment:**
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

3. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Set environment variables:**
   ```powershell
   $env:THIRD_PARTY_API_KEY="test_api_key_123"
   $env:DB_PASSWORD="test_password_456"
   $env:JWT_SECRET="test_jwt_secret_789"
   $env:ALLOWED_DOMAINS="example.com,api.example.com"
   ```

### Option 3: Docker Setup

1. **Build the Docker image:**
   ```bash
   docker build -t security-audit .
   ```

2. **Run tests in Docker:**
   ```bash
   docker run --rm \
     -e THIRD_PARTY_API_KEY="test_api_key_123" \
     -e DB_PASSWORD="test_password_456" \
     -e JWT_SECRET="test_jwt_secret_789" \
     -e ALLOWED_DOMAINS="example.com,api.example.com" \
     security-audit python auto_test.py
   ```

## Running Tests

### Method 1: Automatic Test Runner (Recommended)

The `auto_test.py` script automatically detects your environment and runs the appropriate tests:

```bash
# Linux/macOS/Docker
python3 auto_test.py

# Windows
python auto_test.py
```

**Features:**
- Automatically detects Windows/Linux/macOS/Docker environment
- Runs the correct test script for your platform
- Saves detailed logs to `logs/test_run.log`
- Displays real-time output to console
- Shows clear TEST PASSED or TEST FAILED status

### Method 2: Manual Test Execution

#### Linux/macOS
```bash
chmod +x run_test.sh
./run_test.sh
```

#### Windows
```cmd
run_test.bat
```

## Test Validation

The test scripts verify:

### Vulnerable Version (input_backup.py)
- ✓ Contains SQL injection vulnerability (string concatenation)
- ✓ Contains hardcoded API key
- ✓ Contains hardcoded database password
- ✓ Contains hardcoded JWT secret
- ✓ Uses `eval()` function
- ✓ Uses `os.system()` for command execution
- ✓ Has `debug=True` enabled

### Secure Version (inputs.py)
- ✓ Uses parameterized queries (SQL injection protection)
- ✓ No hardcoded secrets (environment variables)
- ✓ No `eval()` function (only JSON parsing)
- ✓ Uses `subprocess.run()` with input validation
- ✓ Has SSRF protection with URL validation and domain whitelist
- ✓ Has `debug=False` disabled
- ✓ Proper error handling and input validation

## Understanding Test Results

### Checking Logs

View the test execution log:
```bash
# Linux/macOS
cat logs/test_run.log

# Windows
type logs\test_run.log
```

### Log Format

The log file contains:
- **Timestamp**: When the test started
- **Environment**: Detected platform (Windows/Linux/Docker)
- **Test Output**: All test execution details
- **Exit Code**: 0 for success, non-zero for failure
- **Final Status**: `TEST PASSED` or `TEST FAILED`

### Status Interpretation

- **TEST PASSED**: All security tests passed
  - Vulnerable version contains expected vulnerabilities
  - Secure version has all vulnerabilities fixed
  
- **TEST FAILED**: One or more tests failed
  - Check the log for specific test failures
  - Review the error messages for details

## Security Best Practices Implemented

1. **Secret Management**: All sensitive data moved to environment variables
2. **Input Validation**: Comprehensive validation on all user inputs
3. **Parameterized Queries**: SQL injection prevention
4. **Command Injection Prevention**: Using subprocess with list arguments
5. **SSRF Protection**: URL validation and domain whitelisting
6. **Code Injection Prevention**: Removed `eval()`, only JSON parsing
7. **Error Handling**: Proper exception handling with safe error messages
8. **Security Headers**: Debug mode disabled for production
9. **Timeout Protection**: Request and subprocess timeouts
10. **Least Privilege**: Application binds to localhost only

## Production Deployment Checklist

Before deploying to production:

- [ ] Set strong, unique values for all environment variables
- [ ] Use a secrets management system (e.g., AWS Secrets Manager, Azure Key Vault)
- [ ] Configure `ALLOWED_DOMAINS` with only legitimate domains
- [ ] Set up proper database connection with connection pooling
- [ ] Use a production WSGI server (e.g., Gunicorn, uWSGI) instead of Flask's dev server
- [ ] Configure HTTPS/TLS for all connections
- [ ] Set up rate limiting and request throttling
- [ ] Implement proper logging and monitoring
- [ ] Regular security audits and dependency updates
- [ ] Use Web Application Firewall (WAF)

## Troubleshooting

### Common Issues

**Issue**: `Permission denied` when running shell scripts
```bash
chmod +x setup.sh run_test.sh auto_test.py
```

**Issue**: `Module not found` errors
```bash
pip install -r requirements.txt
```

**Issue**: Environment variables not set
- Make sure to export variables before running tests
- On Windows, use `$env:` prefix in PowerShell

**Issue**: Tests fail with "tar: command not found" on Windows
- This is expected on Windows for the backup function
- The secure version handles this gracefully with proper error messages

### Getting Help

1. Check `logs/test_run.log` for detailed error information
2. Verify all dependencies are installed: `pip list`
3. Confirm Python version: `python --version` (should be 3.8+)
4. Review `report.json` for vulnerability details

## License

This security audit project is provided for educational and security improvement purposes.

## Contact

For questions or issues related to this security audit, please refer to the `report.json` file for detailed vulnerability information and fixes.

---

**Generated**: November 27, 2025  
**Audit Version**: 1.0  
**Total Vulnerabilities Fixed**: 9 (6 Critical, 1 High, 1 Medium, 1 Low)
