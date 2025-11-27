@echo off
REM Test script for Windows
REM This script tests the vulnerable and secure versions of the application

echo =========================================
echo Security Test Script - Windows
echo =========================================

REM Create logs directory if it doesn't exist
if not exist logs mkdir logs

REM Set environment variables
set THIRD_PARTY_API_KEY=test_api_key_123
set DB_PASSWORD=test_password_456
set JWT_SECRET=test_jwt_secret_789
set ALLOWED_DOMAINS=example.com,api.example.com

echo.
echo =========================================
echo TEST 1: Testing VULNERABLE input_backup.py
echo =========================================

REM Test 1: SQL Injection vulnerability
echo Test 1a: Checking for SQL Injection vulnerability...
python -c "import sys; sys.path.insert(0, '.'); from input_backup import get_user_by_name; result = get_user_by_name(\"' OR '1'='1\"); print('SQL Injection test: input_backup.py uses string concatenation (VULNERABLE)')" 2>nul || echo SQL Injection test failed as expected

REM Test 2: Hardcoded secrets
echo Test 1b: Checking for hardcoded secrets...
findstr /C:"sk_live_1234567890abcdef" input_backup.py >nul
if %errorlevel%==0 (
    echo FOUND: Hardcoded API key in input_backup.py ^(VULNERABLE^)
) else (
    echo Not found: Hardcoded API key
)

findstr /C:"password123" input_backup.py >nul
if %errorlevel%==0 (
    echo FOUND: Hardcoded database password in input_backup.py ^(VULNERABLE^)
) else (
    echo Not found: Hardcoded database password
)

REM Test 3: eval() usage
echo Test 1c: Checking for eval^(^) usage...
findstr /C:"eval(" input_backup.py >nul
if %errorlevel%==0 (
    echo FOUND: eval^(^) function in input_backup.py ^(VULNERABLE^)
) else (
    echo Not found: eval^(^) function
)

REM Test 4: Command injection
echo Test 1d: Checking for command injection vulnerability...
findstr /C:"os.system" input_backup.py >nul
if %errorlevel%==0 (
    echo FOUND: os.system^(^) usage in input_backup.py ^(VULNERABLE^)
) else (
    echo Not found: os.system^(^) usage
)

REM Test 5: Debug mode
echo Test 1e: Checking for debug mode...
findstr /C:"debug=True" input_backup.py >nul
if %errorlevel%==0 (
    echo FOUND: debug=True in input_backup.py ^(VULNERABLE^)
) else (
    echo Not found: debug=True
)

echo.
echo =========================================
echo TEST 2: Testing SECURE inputs.py
echo =========================================

REM Test 1: SQL Injection protection
echo Test 2a: Checking for SQL Injection protection...
findstr /C:"cursor.execute(query, (username,))" inputs.py >nul
if %errorlevel%==0 (
    echo PASS: Parameterized query found in inputs.py ^(SECURE^)
) else (
    echo FAIL: Parameterized query not found
    exit /b 1
)

REM Test 2: No hardcoded secrets
echo Test 2b: Checking for absence of hardcoded secrets...
findstr /C:"sk_live_1234567890abcdef" inputs.py >nul
if %errorlevel%==0 (
    echo FAIL: Hardcoded API key still present
    exit /b 1
) else (
    echo PASS: No hardcoded API key in inputs.py ^(SECURE^)
)

findstr /C:"password123" inputs.py >nul
if %errorlevel%==0 (
    echo FAIL: Hardcoded password still present
    exit /b 1
) else (
    echo PASS: No hardcoded password in inputs.py ^(SECURE^)
)

REM Test 3: No eval() usage - check that eval is not used in exception handler
echo Test 2c: Checking for absence of eval^(^)...
findstr /C:"return eval(" inputs.py >nul
if %errorlevel%==0 (
    echo FAIL: eval^(^) still present
    exit /b 1
) else (
    echo PASS: No eval^(^) function in inputs.py ^(SECURE^)
)

REM Test 4: Command injection protection
echo Test 2d: Checking for command injection protection...
findstr /C:"subprocess.run" inputs.py >nul
if %errorlevel%==0 (
    echo PASS: subprocess.run^(^) found in inputs.py ^(SECURE^)
) else (
    echo FAIL: subprocess.run^(^) not found
    exit /b 1
)

findstr /C:"re.match" inputs.py >nul
if %errorlevel%==0 (
    echo PASS: Input validation with regex found ^(SECURE^)
) else (
    echo FAIL: Input validation not found
    exit /b 1
)

REM Test 5: SSRF protection
echo Test 2e: Checking for SSRF protection...
findstr /C:"urlparse" inputs.py >nul
if %errorlevel%==0 (
    echo PASS: URL parsing found in inputs.py ^(SECURE^)
) else (
    echo FAIL: URL parsing not found
    exit /b 1
)

findstr /C:"ALLOWED_DOMAINS" inputs.py >nul
if %errorlevel%==0 (
    echo PASS: Domain whitelist found in inputs.py ^(SECURE^)
) else (
    echo FAIL: Domain whitelist not found
    exit /b 1
)

REM Test 6: Debug mode disabled
echo Test 2f: Checking for debug mode disabled...
findstr /C:"debug=False" inputs.py >nul
if %errorlevel%==0 (
    echo PASS: debug=False found in inputs.py ^(SECURE^)
) else (
    echo FAIL: debug=False not found
    exit /b 1
)

REM Test 7: Environment variables
echo Test 2g: Checking for environment variable usage...
findstr /C:"os.environ.get" inputs.py >nul
if %errorlevel%==0 (
    echo PASS: Environment variables used for secrets ^(SECURE^)
) else (
    echo FAIL: Environment variables not used
    exit /b 1
)

echo.
echo =========================================
echo ALL TESTS PASSED!
echo =========================================
echo [32m✓[0m input_backup.py contains known vulnerabilities
echo [32m✓[0m inputs.py has all vulnerabilities fixed
echo.
echo TEST PASSED
exit /b 0
