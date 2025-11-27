#!/usr/bin/env bash
set -e
python -m venv .venv
. .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
# Run tests against repaired code by default
./run_test.sh inputs.py
