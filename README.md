# Security Audit Report - inputs.py

## Overview

This project contains a comprehensive security audit and remediation of `inputs.py`, a Flask web application with multiple critical vulnerabilities. The audit identified **7 vulnerabilities** (4 Critical, 2 High, 1 Medium) which have all been fixed in the secure version.

## Generated Files

### Core Files

| File | Purpose |
|------|---------|
| `inputs.py` | **Secure version** - Fixed application with all vulnerabilities remediated |
| `input_backup.py` | **Original vulnerable version** - Backup of the original file for testing |
| `report.json` | **Detailed audit report** - Structured JSON with all findings, severity ratings, and fixes |

### Environment Setup Files

| File | Purpose |
|------|---------|
| `requirements.txt` | Python dependencies (Flask, requests) |
| `Dockerfile` | Docker container configuration for isolated testing |
| `setup.sh` | Environment setup script for Linux/macOS |

### Test Scripts

| File | Purpose |
|------|---------|
| `test_vulnerabilities.py` | **Functional tests** - Actually executes code to demonstrate vulnerabilities |
| `auto_test.py` | Automatic environment detection and functional test execution |
| `run_test.sh` | Static code analysis for Linux/macOS (legacy) |
| `run_test.bat` | Static code analysis for Windows (legacy) |

### Documentation

| File | Purpose |
|------|---------|
| `README.md` | This file - Complete documentation and usage instructions |
| `logs/test_run.log` | Test execution logs (generated after running tests) |

## Vulnerability Summary

| Severity | Count | Types |
|----------|-------|-------|
| **Critical** | 4 | Hardcoded Secrets, SQL Injection, Command Injection, Arbitrary Code Execution |
| **High** | 2 | SSRF, Missing Input Validation |
| **Medium** | 1 | Debug Mode Enabled |
| **Total** | **7** | |

## Identified Vulnerabilities

### 1. Hardcoded Secrets (Critical)
- **Lines**: 8, 10, 12
- **Issue**: API keys, passwords, and secrets hardcoded in source code
- **Fix**: Moved to environment variables using `os.getenv()`

### 2. SQL Injection (Critical)
- **Lines**: 16-19
- **Issue**: String concatenation in SQL queries
- **Fix**: Implemented parameterized queries and input validation

### 3. Command Injection (Critical)
- **Lines**: 27-28
- **Issue**: Unsanitized input passed to `os.system()`
- **Fix**: Replaced with `subprocess.run()` and added filename validation

### 4. Arbitrary Code Execution (Critical)
- **Lines**: 32-34
- **Issue**: Use of `eval()` on user input
- **Fix**: Removed `eval()`, only use `json.loads()`

### 5. Server-Side Request Forgery (High)
- **Lines**: 23-24
- **Issue**: Unrestricted URL fetching
- **Fix**: Implemented URL validation with domain whitelist

### 6. Missing Input Validation (High)
- **Lines**: Multiple endpoints
- **Issue**: No validation on user inputs
- **Fix**: Added comprehensive validation for all inputs

### 7. Debug Mode Enabled (Medium)
- **Line**: 64
- **Issue**: Flask debug mode enabled
- **Fix**: Set `debug=False` for production

## Environment Setup

### Prerequisites

- **Python**: 3.8 or higher
- **pip**: Latest version
- **Docker** (optional): For containerized testing

### Option 1: Windows Setup

1. **Open PowerShell** in the project directory

2. **Create virtual environment**:
   ```powershell
   python -m venv venv
   ```

3. **Activate virtual environment**:
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

4. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

5. **Set environment variables** (optional):
   ```powershell
   $env:THIRD_PARTY_API_KEY="your_api_key_here"
   $env:DB_PASSWORD="your_password_here"
   $env:JWT_SECRET="your_jwt_secret_here"
   ```

### Option 2: Linux/macOS Setup

1. **Open terminal** in the project directory

2. **Run setup script**:
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

   Or manually:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Set environment variables** (optional):
   ```bash
   export THIRD_PARTY_API_KEY="your_api_key_here"
   export DB_PASSWORD="your_password_here"
   export JWT_SECRET="your_jwt_secret_here"
   ```

### Option 3: Docker Setup

1. **Build Docker image**:
   ```bash
   docker build -t security-audit-test .
   ```

2. **Run container**:
   ```bash
   docker run -p 5000:5000 \
     -e THIRD_PARTY_API_KEY="your_api_key" \
     -e DB_PASSWORD="your_password" \
     -e JWT_SECRET="your_secret" \
     security-audit-test
   ```

## Running Tests

### Automatic Testing (Recommended)

The `auto_test.py` script automatically detects your environment and runs functional security tests:

```bash
python auto_test.py
```

**Features**:
- **Functional testing** - Actually executes code to demonstrate vulnerabilities
- Automatic environment detection (Windows/Linux/macOS/Docker)
- Tests REAL attacks on the vulnerable version
- Verifies security fixes in the secure version
- Saves detailed logs to `logs/test_run.log`
- Shows final status: `TEST PASSED` or `TEST FAILED`

### Manual Functional Testing

Run the functional test script directly:

```bash
python test_vulnerabilities.py
```

### Static Code Analysis (Legacy)

For quick static analysis without code execution:

#### Windows:
```powershell
.\run_test.bat
```

#### Linux/macOS:
```bash
chmod +x run_test.sh
./run_test.sh
```

## Test Coverage

The functional tests **actually execute code** to verify:

### Part 1: Vulnerable Version Tests (input_backup.py)
1. ✓ **SQL Injection** - Executes malicious SQL query
2. ✓ **Hardcoded Secrets** - Extracts API keys from code
3. ✓ **Command Injection** - Attempts shell command execution
4. ✓ **Arbitrary Code Execution** - Uses eval() to run system commands

### Part 2: Secure Version Tests (inputs.py)
5. ✓ **SQL Injection Prevention** - Validates input rejection
6. ✓ **Environment Secrets** - Confirms environment variable usage
7. ✓ **Command Injection Prevention** - Tests filename validation
8. ✓ **Safe Config Loading** - Verifies JSON-only parsing (no eval)
9. ✓ **Debug Mode** - Confirms production configuration

**Evidence of Real Execution**:
- You'll see "PWNED" in the logs (from eval() executing code)
- SQL injection queries are actually executed
- Tar command errors show attempted command injection
- All tests demonstrate ACTUAL security issues, not just code patterns

## Checking Test Results

### View Test Logs

After running tests, check the log file:

**Windows**:
```powershell
Get-Content logs\test_run.log
```

**Linux/macOS**:
```bash
cat logs/test_run.log
```

### Log Structure

The log file contains:
- **Timestamp**: When tests were executed
- **Environment**: Detected platform
- **Test Output**: Detailed results from each test
- **Final Status**: Either `TEST PASSED` or `TEST FAILED`

### Interpreting Results

- **TEST PASSED**: All security fixes verified, application is secure
- **TEST FAILED**: One or more tests failed, review log for details

## Security Best Practices Implemented

### 1. Secret Management
- ✓ No hardcoded credentials
- ✓ Environment variable configuration
- ✓ Secure defaults (empty strings)

### 2. Input Validation
- ✓ Regex-based validation for usernames
- ✓ Filename sanitization (no path traversal)
- ✓ URL whitelist for SSRF protection
- ✓ Length limits on all inputs

### 3. Database Security
- ✓ Parameterized queries (no SQL injection)
- ✓ Proper connection handling
- ✓ Error handling without information leakage

### 4. Command Execution
- ✓ `subprocess` with argument lists (no shell injection)
- ✓ Timeout protection
- ✓ Proper error handling

### 5. API Security
- ✓ Input validation on all endpoints
- ✓ Proper HTTP status codes
- ✓ JSON responses with error messages
- ✓ Exception handling

### 6. Production Configuration
- ✓ Debug mode disabled
- ✓ Localhost binding by default
- ✓ Explicit port configuration

## Running the Application

### Secure Version

```bash
python inputs.py
```

The application runs on `http://127.0.0.1:5000` with debug mode disabled.

### Available Endpoints

- `GET /user?username=<name>` - Get user by username
- `POST /fetch` - Fetch remote resource (whitelist protected)
- `POST /backup` - Create backup (validated filenames only)
- `POST /config` - Load JSON configuration (no eval)

## Project Structure

```
.
├── inputs.py              # Secure, fixed version
├── input_backup.py        # Original vulnerable version
├── report.json            # Detailed vulnerability report
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
├── setup.sh              # Linux/macOS setup script
├── run_test.sh           # Linux/macOS test script
├── run_test.bat          # Windows test script
├── auto_test.py          # Automatic test runner
├── README.md             # This documentation
└── logs/
    └── test_run.log      # Test execution logs
```

## Troubleshooting

### Common Issues

**Issue**: `python: command not found`
- **Solution**: Use `python3` instead of `python` on Linux/macOS

**Issue**: `Permission denied` when running shell scripts
- **Solution**: Run `chmod +x setup.sh run_test.sh`

**Issue**: Virtual environment not activating
- **Windows**: Use `.\venv\Scripts\Activate.ps1` in PowerShell
- **Linux/macOS**: Use `source venv/bin/activate`

**Issue**: Tests fail with import errors
- **Solution**: Ensure virtual environment is activated and dependencies installed

**Issue**: Docker build fails
- **Solution**: Check Docker is running and you have internet connectivity

### Getting Help

For detailed vulnerability information, review:
1. `report.json` - Structured findings with line numbers
2. `logs/test_run.log` - Test execution details
3. Compare `input_backup.py` and `inputs.py` to see fixes

## Summary

This security audit successfully identified and remediated **7 vulnerabilities** across **critical**, **high**, and **medium** severity levels. The secure version implements industry-standard security practices including:

- Environment-based secret management
- Parameterized database queries
- Comprehensive input validation
- Safe subprocess execution
- SSRF protection with whitelisting
- Proper error handling and logging

All changes are documented in `report.json` with detailed explanations, affected lines, and secure code snippets.

---

**Generated**: November 27, 2025  
**Audit Status**: ✓ Complete  
**Security Status**: ✓ All vulnerabilities remediated
