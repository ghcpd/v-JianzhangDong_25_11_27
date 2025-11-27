#!/usr/bin/env bash
set -euo pipefail

python -m venv .venv
. .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# create a simple sqlite db used by tests
python - <<'PY'
import sqlite3
conn = sqlite3.connect('user.db')
cur = conn.cursor()
cur.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT)')
cur.execute("INSERT OR REPLACE INTO users (id, name, email) VALUES (1, 'alice', 'alice@example.com')")
conn.commit()
conn.close()
print('Database created with sample user')
PY
