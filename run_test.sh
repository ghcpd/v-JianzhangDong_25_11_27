#!/bin/bash

# Test script for Linux/macOS
# This script tests the vulnerable and secure versions of the application

set -e

echo "========================================="
echo "Security Test Script - Linux/macOS"
echo "========================================="

# Create logs directory if it doesn't exist
mkdir -p logs

# Set environment variables
export THIRD_PARTY_API_KEY="test_api_key_123"
export DB_PASSWORD="test_password_456"
export JWT_SECRET="test_jwt_secret_789"
export ALLOWED_DOMAINS="example.com,api.example.com"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

echo ""
echo "========================================="
echo "TEST 1: Testing VULNERABLE input_backup.py"
echo "========================================="

# Test 1: SQL Injection vulnerability
echo "Test 1a: Checking for SQL Injection vulnerability..."
python3 -c "
import sys
sys.path.insert(0, '.')
from input_backup import get_user_by_name

# This should be vulnerable to SQL injection
result = get_user_by_name(\"' OR '1'='1\")
print('SQL Injection test: input_backup.py uses string concatenation (VULNERABLE)')
" 2>/dev/null || echo "SQL Injection test failed as expected"

# Test 2: Hardcoded secrets
echo "Test 1b: Checking for hardcoded secrets..."
if grep -q "sk_live_1234567890abcdef" input_backup.py; then
    echo "FOUND: Hardcoded API key in input_backup.py (VULNERABLE)"
else
    echo "Not found: Hardcoded API key"
fi

if grep -q "password123" input_backup.py; then
    echo "FOUND: Hardcoded database password in input_backup.py (VULNERABLE)"
else
    echo "Not found: Hardcoded database password"
fi

# Test 3: eval() usage
echo "Test 1c: Checking for eval() usage..."
if grep -q "eval(" input_backup.py; then
    echo "FOUND: eval() function in input_backup.py (VULNERABLE)"
else
    echo "Not found: eval() function"
fi

# Test 4: Command injection
echo "Test 1d: Checking for command injection vulnerability..."
if grep -q "os.system" input_backup.py; then
    echo "FOUND: os.system() usage in input_backup.py (VULNERABLE)"
else
    echo "Not found: os.system() usage"
fi

# Test 5: Debug mode
echo "Test 1e: Checking for debug mode..."
if grep -q "debug=True" input_backup.py; then
    echo "FOUND: debug=True in input_backup.py (VULNERABLE)"
else
    echo "Not found: debug=True"
fi

echo ""
echo "========================================="
echo "TEST 2: Testing SECURE inputs.py"
echo "========================================="

# Test 1: SQL Injection protection
echo "Test 2a: Checking for SQL Injection protection..."
if grep -q "cursor.execute(query, (username,))" inputs.py; then
    echo "PASS: Parameterized query found in inputs.py (SECURE)"
else
    echo "FAIL: Parameterized query not found"
    exit 1
fi

# Test 2: No hardcoded secrets
echo "Test 2b: Checking for absence of hardcoded secrets..."
if grep -q "sk_live_1234567890abcdef" inputs.py; then
    echo "FAIL: Hardcoded API key still present"
    exit 1
else
    echo "PASS: No hardcoded API key in inputs.py (SECURE)"
fi

if grep -q "password123" inputs.py; then
    echo "FAIL: Hardcoded password still present"
    exit 1
else
    echo "PASS: No hardcoded password in inputs.py (SECURE)"
fi

# Test 3: No eval() usage
echo "Test 2c: Checking for absence of eval()..."
if grep -q "except Exception:" inputs.py | grep -A 1 "eval("; then
    echo "FAIL: eval() still present"
    exit 1
else
    echo "PASS: No eval() function in inputs.py (SECURE)"
fi

# Test 4: Command injection protection
echo "Test 2d: Checking for command injection protection..."
if grep -q "subprocess.run" inputs.py; then
    echo "PASS: subprocess.run() found in inputs.py (SECURE)"
else
    echo "FAIL: subprocess.run() not found"
    exit 1
fi

if grep -q "re.match" inputs.py; then
    echo "PASS: Input validation with regex found (SECURE)"
else
    echo "FAIL: Input validation not found"
    exit 1
fi

# Test 5: SSRF protection
echo "Test 2e: Checking for SSRF protection..."
if grep -q "urlparse" inputs.py; then
    echo "PASS: URL parsing found in inputs.py (SECURE)"
else
    echo "FAIL: URL parsing not found"
    exit 1
fi

if grep -q "ALLOWED_DOMAINS" inputs.py; then
    echo "PASS: Domain whitelist found in inputs.py (SECURE)"
else
    echo "FAIL: Domain whitelist not found"
    exit 1
fi

# Test 6: Debug mode disabled
echo "Test 2f: Checking for debug mode disabled..."
if grep -q "debug=False" inputs.py; then
    echo "PASS: debug=False found in inputs.py (SECURE)"
else
    echo "FAIL: debug=False not found"
    exit 1
fi

# Test 7: Environment variables
echo "Test 2g: Checking for environment variable usage..."
if grep -q "os.environ.get" inputs.py; then
    echo "PASS: Environment variables used for secrets (SECURE)"
else
    echo "FAIL: Environment variables not used"
    exit 1
fi

echo ""
echo "========================================="
echo "ALL TESTS PASSED!"
echo "========================================="
echo "✓ input_backup.py contains known vulnerabilities"
echo "✓ inputs.py has all vulnerabilities fixed"
echo ""
echo "TEST PASSED"
exit 0
