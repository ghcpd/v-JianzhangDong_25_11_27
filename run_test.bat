@echo off
REM run_test.bat - Test script for Windows

echo Starting security tests...
echo ================================

REM Test 1: SQL Injection vulnerability in original file
echo.
echo Test 1: Checking for SQL Injection vulnerability in input_backup.py
echo Expected: FAIL (contains string concatenation in SQL query)

findstr "'{username}'" input_backup.py >nul
if errorlevel 1 (
    echo X TEST FAILED: SQL injection vulnerability not found
    exit /b 1
)
echo + TEST PASSED: SQL injection vulnerability found in original file

REM Test 2: Check for hardcoded secrets in original file
echo.
echo Test 2: Checking for hardcoded secrets in input_backup.py
echo Expected: FAIL (contains hardcoded secrets)

findstr "sk_live_1234567890abcdef" input_backup.py >nul
if errorlevel 1 (
    echo X TEST FAILED: No hardcoded secrets found
    exit /b 1
)
echo + TEST PASSED: Hardcoded secrets found in original file

REM Test 3: Verify secure version uses environment variables
echo.
echo Test 3: Verifying inputs.py uses environment variables
echo Expected: PASS (uses os.getenv)

findstr "os.getenv" inputs.py >nul
if errorlevel 1 (
    echo X TEST FAILED: Secure version doesn't use environment variables
    exit /b 1
)
echo + TEST PASSED: Secure version uses environment variables

REM Test 4: Verify parameterized queries in secure version
echo.
echo Test 4: Verifying inputs.py uses parameterized queries
echo Expected: PASS (uses ? placeholder)

findstr "cursor.execute(query, (username,))" inputs.py >nul
if errorlevel 1 (
    echo X TEST FAILED: Secure version doesn't use parameterized queries
    exit /b 1
)
echo + TEST PASSED: Secure version uses parameterized queries

REM Test 5: Verify eval() is removed from secure version
echo.
echo Test 5: Verifying inputs.py doesn't use eval()
echo Expected: PASS (no eval function)

findstr /R "eval(.*)" inputs.py >nul
if %errorlevel% equ 0 (
    echo X TEST FAILED: Secure version still contains eval
    exit /b 1
)
echo + TEST PASSED: Secure version doesn't use eval()

REM Test 6: Verify subprocess is used instead of os.system
echo.
echo Test 6: Verifying inputs.py uses subprocess instead of os.system
echo Expected: PASS (uses subprocess.run)

findstr "subprocess.run" inputs.py >nul
if errorlevel 1 (
    echo X TEST FAILED: Secure version doesn't use subprocess
    exit /b 1
)
echo + TEST PASSED: Secure version uses subprocess

REM Test 7: Verify debug mode is disabled
echo.
echo Test 7: Verifying inputs.py has debug=False
echo Expected: PASS (debug=False)

findstr "debug=False" inputs.py >nul
if errorlevel 1 (
    echo X TEST FAILED: Debug mode is not properly disabled
    exit /b 1
)
echo + TEST PASSED: Debug mode is disabled

REM Test 8: Verify input validation functions exist
echo.
echo Test 8: Verifying input validation functions exist
echo Expected: PASS (validation functions present)

findstr "def validate_username" inputs.py >nul
if errorlevel 1 (
    echo X TEST FAILED: Missing validate_username function
    exit /b 1
)

findstr "def validate_filename" inputs.py >nul
if errorlevel 1 (
    echo X TEST FAILED: Missing validate_filename function
    exit /b 1
)

findstr "def validate_url" inputs.py >nul
if errorlevel 1 (
    echo X TEST FAILED: Missing validate_url function
    exit /b 1
)
echo + TEST PASSED: Input validation functions are present

echo.
echo ================================
echo All tests completed successfully!
echo TEST PASSED
exit /b 0
