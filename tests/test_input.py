import argparse
import re
import sys


def check_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()

    errors = []

    # Hardcoded secrets (simple heuristics)
    if 'sk_live_' in content:
        errors.append('Hardcoded third-party API key (sk_live_) found')
    if 'password123' in content:
        errors.append('Hardcoded DB password found')
    if 'my_jwt_secret_key' in content or re.search(r"JWT_SECRET\s*=\s*\".+\"", content):
        errors.append('Hardcoded JWT secret found')

    # SQL injection detection: f-strings with WHERE name = '
    if "WHERE name = '" in content:
        errors.append('Possible SQL injection via string formatting')

    # os.system usage
    if 'os.system(' in content:
        errors.append('os.system use found (potential command injection)')

    # eval usage - ignore docstring/comment mentions of 'Do not use eval()'
    for i, line in enumerate(content.splitlines()):
        if 'eval(' in line:
            lower = line.strip().lower()
            if lower.startswith('#') or 'do not use eval' in lower:
                continue
            errors.append('eval() usage found (RCE risk)')
            break

    # debug=True in app.run
    if 'app.run(debug=True)' in content:
        errors.append('app.run(debug=True) found (debug mode enabled)')

    # requests.get without timeout
    for line in content.splitlines():
        if 'requests.get(' in line and 'timeout=' not in line:
            errors.append('requests.get without timeout found')
            break

    # Ensure tarfile usage instead of os.system tar
    if 'tarfile.open' not in content and 'os.system' in content:
        errors.append('tarfile not used; os.system tar present')

    # Ensure URL validation exists
    if 'urlparse(' not in content or '_is_private_ip' not in content:
        errors.append('Missing URL validation / SSRF protections')

    # Username regex presence
    if 'USERNAME_RE' not in content:
        errors.append('USERNAME_RE validation missing')

    return errors


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('file', nargs='?', default='inputs.py')
    args = parser.parse_args()

    errs = check_file(args.file)
    if errs:
        print('TEST FAILED:\n')
        for e in errs:
            print('- ' + e)
        sys.exit(1)
    else:
        print('TEST PASSED')
        sys.exit(0)
