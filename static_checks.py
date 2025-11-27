#!/usr/bin/env python3
import re
import sys

FILE = 'inputs.py'

with open(FILE, 'r', encoding='utf-8') as f:
    content = f.read()

issues = []

# 1. Hardcoded API key
if re.search(r'sk_live_[0-9a-fA-F]+', content):
    issues.append('Hardcoded third-party API key (sk_live_... found)')

# 2. Hardcoded DB password
if re.search(r"DB_PASSWORD\s*=\s*['\"]", content):
    issues.append('Hardcoded DB_PASSWORD found')

# 3. Hardcoded JWT secret
if re.search(r"JWT_SECRET\s*=\s*['\"]", content):
    issues.append('Hardcoded JWT_SECRET found')

# 4. eval usage
if re.search(r"\beval\s*\(", content):
    issues.append('Use of eval() detected')

# 5. os.system tar usage
if re.search(r"os\.system\s*\(.*tar\s*-czf", content):
    issues.append('os.system tar usage (command injection risk)')

# 6. SQL injection (f-string used in SELECT)
if re.search(r"f\s*\"SELECT.*FROM users WHERE name", content) or re.search(r"WHERE name\s*=\s*'\{username\}'", content):
    issues.append('Unparameterized SQL query detected (possible SQL injection)')

# 7. requests.get without timeout
for line in content.splitlines():
    if 'requests.get(' in line and 'timeout=' not in line:
        issues.append('requests.get call without timeout or validation detected (possible SSRF)')
        break

# 8. debug mode
if re.search(r"app\.run\s*\(.*debug\s*=\s*True", content):
    issues.append('Flask debug mode enabled in app.run()')

if issues:
    print('Issues found:')
    for i, it in enumerate(issues, 1):
        print(f"{i}. {it}")
    sys.exit(1)
else:
    print('No issues found')
    sys.exit(0)
