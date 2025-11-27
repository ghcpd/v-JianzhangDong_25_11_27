import os
import argparse
import re

LOG_FILE = os.path.join('logs', 'test_run.log')

parser = argparse.ArgumentParser(description='Sanitize a log file by removing non-printable or non-ascii characters')
parser.add_argument('--strip-non-ascii', action='store_true', help='Remove non-ascii characters')
args = parser.parse_args()

print('Sanitizing', LOG_FILE)

if not os.path.exists(LOG_FILE):
    print('No log file found to sanitize')
    raise SystemExit(1)

# Read raw bytes and decode preserving byte values, then normalize
with open(LOG_FILE, 'rb') as f:
    raw = f.read()

text = raw.decode('latin1')

# Remove control characters except newline, carriage return, tab
text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F]', '', text)

if args.strip_non_ascii:
    # Keep only ASCII printable characters plus newline/tab
    text = ''.join(ch for ch in text if (32 <= ord(ch) <= 126) or ch in '\n\r\t')

# Replace sequences of non-printable whitespace with single newline
text = re.sub(r'[\r\n\t]+', '\n', text)

with open(LOG_FILE, 'w', encoding='utf-8', errors='replace') as f:
    f.write(text)

print('Sanitization complete')
