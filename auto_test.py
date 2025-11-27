#!/usr/bin/env python3
import platform
import subprocess
from datetime import datetime
import os

LOG_DIR = 'logs'
LOG_FILE = os.path.join(LOG_DIR, 'test_run.log')

os.makedirs(LOG_DIR, exist_ok=True)

def write_log(line):
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(line + '\n')


def run_command(cmd, shell=False):
    t = datetime.utcnow().isoformat() + 'Z'
    write_log(f"[{t}] Running: {cmd}")
    try:
        res = subprocess.run(cmd, shell=shell, check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        write_log(res.stdout)
        write_log(f"[{t}] TEST PASSED")
        return 0
    except subprocess.CalledProcessError as e:
        write_log(e.stdout or str(e))
        write_log(f"[{t}] TEST FAILED")
        return e.returncode


def main():
    system = platform.system()
    if system == 'Windows':
        cmd = ['cmd', '/c', 'run_test.bat']
    else:
        cmd = ['bash', './run_test.sh']

    exit_code = run_command(cmd)
    return exit_code

if __name__ == '__main__':
    raise SystemExit(main())
