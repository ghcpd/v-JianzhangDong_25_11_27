#!/usr/bin/env python3
import re
import sys
import json
from datetime import datetime
import os

FILES = ['inputs.py', 'input_backup.py']
LOG_FILE = 'logs/test_run.log'

checks = [
    ("Hardcoded third-party API key", lambda c: bool(re.search(r'sk_live_[0-9a-fA-F]+', c))),
    ("Hardcoded DB_PASSWORD", lambda c: bool(re.search(r"DB_PASSWORD\s*=\s*['\"]", c))),
    ("Hardcoded JWT_SECRET", lambda c: bool(re.search(r"JWT_SECRET\s*=\s*['\"]", c))),
    ("Use of eval()", lambda c: bool(re.search(r"\beval\s*\(", c))),
    ("os.system tar usage (possible command injection)", lambda c: bool(re.search(r"os\.system\s*\(.*tar\s*-czf", c))),
    ("Unparameterized SQL (f-string in SELECT)", lambda c: bool(re.search(r"f\s*\"SELECT.*FROM users WHERE name", c) or re.search(r"WHERE name\s*=\s*'\{username\}'", c))),
    ("requests.get without timeout", lambda c: any('requests.get(' in line and 'timeout=' not in line for line in c.splitlines())),
    ("Flask debug mode enabled (app.run(debug=True))", lambda c: bool(re.search(r"app\.run\s*\([^)]*debug\s*=\s*True", c)))
]

os.makedirs('logs', exist_ok=True)

results = {}

for file in FILES:
    try:
        with open(file, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        results[file] = {"error": f"Unable to read file: {e}"}
        continue

    file_issues = []
    for name, check in checks:
        try:
            if check(content):
                file_issues.append(name)
        except Exception as e:
            file_issues.append(f"{name} (check failed: {e})")

    results[file] = {"issues": file_issues}

# Print results and write to log
timestamp = datetime.utcnow().isoformat() + 'Z'
summary_lines = [f"[{timestamp}] Security check results:"]
for file, r in results.items():
    if r.get('error'):
        summary_lines.append(f" - {file}: ERROR: {r['error']}")
    else:
        issues = r.get('issues', [])
        if issues:
            summary_lines.append(f" - {file}: FAIL ({len(issues)} issues)")
            for issue in issues:
                summary_lines.append(f"    * {issue}")
        else:
            summary_lines.append(f" - {file}: PASS (no issues detected)")

# Write to logs
with open(LOG_FILE, 'a', encoding='utf-8') as f:
    for line in summary_lines:
        f.write(line + '\n')

# Print to stdout
for line in summary_lines:
    print(line)

# Return non-zero if any file contains issues
exit_code = 0
for file, r in results.items():
    if 'issues' in r and r['issues']:
        exit_code = 1

sys.exit(exit_code)
