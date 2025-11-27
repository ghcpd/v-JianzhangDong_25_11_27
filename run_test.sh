#!/bin/bash

# run_test.sh - Test script for Linux/macOS

echo "Starting security tests..."
echo "================================"

# Test 1: SQL Injection vulnerability in original file
echo ""
echo "Test 1: Checking for SQL Injection vulnerability in input_backup.py"
echo "Expected: FAIL (contains string concatenation in SQL query)"

if grep -q "'{username}'" input_backup.py; then
    echo "✓ TEST PASSED: SQL injection vulnerability found in original file as expected"
else
    echo "❌ TEST FAILED: SQL injection vulnerability not found (unexpected)"
    exit 1
fi

# Test 2: Check for hardcoded secrets in original file
echo ""
echo "Test 2: Checking for hardcoded secrets in input_backup.py"
echo "Expected: FAIL (contains hardcoded secrets)"

if grep -q "sk_live_1234567890abcdef" input_backup.py; then
    echo "✓ TEST PASSED: Hardcoded secrets found in original file as expected"
else
    echo "❌ TEST FAILED: No hardcoded secrets found (unexpected)"
    exit 1
fi

# Test 3: Verify secure version uses environment variables
echo ""
echo "Test 3: Verifying inputs.py uses environment variables"
echo "Expected: PASS (uses os.getenv)"

if grep -q "os.getenv" inputs.py; then
    echo "✓ TEST PASSED: Secure version uses environment variables"
else
    echo "❌ TEST FAILED: Secure version doesn't use environment variables"
    exit 1
fi

# Test 4: Verify parameterized queries in secure version
echo ""
echo "Test 4: Verifying inputs.py uses parameterized queries"
echo "Expected: PASS (uses ? placeholder)"

if grep -q "cursor.execute(query, (username,))" inputs.py; then
    echo "✓ TEST PASSED: Secure version uses parameterized queries"
else
    echo "❌ TEST FAILED: Secure version doesn't use parameterized queries"
    exit 1
fi

# Test 5: Verify eval() is removed from secure version
echo ""
echo "Test 5: Verifying inputs.py doesn't use eval()"
echo "Expected: PASS (no eval() function)"

if grep -E "eval\(.*\)" inputs.py | grep -v "# " | grep -v "without eval" > /dev/null; then
    echo "❌ TEST FAILED: Secure version still contains eval()"
    exit 1
else
    echo "✓ TEST PASSED: Secure version doesn't use eval()"
fi

# Test 6: Verify subprocess is used instead of os.system
echo ""
echo "Test 6: Verifying inputs.py uses subprocess instead of os.system"
echo "Expected: PASS (uses subprocess.run)"

if grep -q "subprocess.run" inputs.py; then
    echo "✓ TEST PASSED: Secure version uses subprocess"
else
    echo "❌ TEST FAILED: Secure version doesn't use subprocess"
    exit 1
fi

# Test 7: Verify debug mode is disabled
echo ""
echo "Test 7: Verifying inputs.py has debug=False"
echo "Expected: PASS (debug=False)"

if grep -q "debug=False" inputs.py; then
    echo "✓ TEST PASSED: Debug mode is disabled"
else
    echo "❌ TEST FAILED: Debug mode is not properly disabled"
    exit 1
fi

# Test 8: Verify input validation functions exist
echo ""
echo "Test 8: Verifying input validation functions exist"
echo "Expected: PASS (validation functions present)"

if grep -q "def validate_username" inputs.py && grep -q "def validate_filename" inputs.py && grep -q "def validate_url" inputs.py; then
    echo "✓ TEST PASSED: Input validation functions are present"
else
    echo "❌ TEST FAILED: Missing input validation functions"
    exit 1
fi

echo ""
echo "================================"
echo "All tests completed successfully!"
echo "TEST PASSED"
exit 0
