import os
import platform
import subprocess
from datetime import datetime
import argparse

LOG_PATH = os.path.join('logs', 'test_run.log')

os.makedirs('logs', exist_ok=True)

def is_docker():
    # Simple heuristic: check /.dockerenv or cgroup
    if os.path.exists('/.dockerenv'):
        return True
    try:
        with open('/proc/1/cgroup', 'rt') as f:
            if 'docker' in f.read() or 'kubepods' in f.read():
                return True
    except Exception:
        pass
    return False


def run_tests(all_files=False):
    system = platform.system()
    # Choose script - if all_files is True, run the 'run_all_tests' wrappers
    if system == 'Windows':
        cmd = ['cmd.exe', '/c', 'run_test.bat']
        cmd_all = ['cmd.exe', '/c', 'run_all_tests.bat']
    else:
        cmd = ['/bin/bash', '-lc', './run_test.sh']
        cmd_all = ['/bin/bash', '-lc', './run_all_tests.sh']

    # If Docker and not windows, use shell script
    if is_docker() and system != 'Windows':
        cmd = ['/bin/bash', '-lc', './run_test.sh']
        cmd_all = ['/bin/bash', '-lc', './run_all_tests.sh']

    chosen_cmd = cmd_all if all_files else cmd

    start = datetime.utcnow().isoformat() + 'Z'
    with open(LOG_PATH, 'a', encoding='utf-8', errors='replace') as log_file:
        log_file.write(f'[{start}] Starting tests on {system}\n')
        log_file.flush()
        try:
            proc = subprocess.run(chosen_cmd, capture_output=True, text=True)
            # Write output using utf-8 encoding and replace problematic characters
            write_out = (proc.stdout or '')
            write_err = (proc.stderr or '')
            log_file.write(write_out)
            log_file.write(write_err)
            status = 'TEST PASSED' if proc.returncode == 0 else 'TEST FAILED'
        except Exception as e:
            log_file.write(str(e) + '\n')
            status = 'TEST FAILED'
        end = datetime.utcnow().isoformat() + 'Z'
        log_file.write(f'[{end}] {status}\n')
        log_file.flush()

    # Run a quick sanitization to normalize logfile encoding
    try:
        subprocess.run(['python', 'clean_log.py', '--strip-non-ascii'], check=True)
    except Exception:
        pass

    print(status)
    return 0 if status == 'TEST PASSED' else 1


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--all', action='store_true', help='Run tests for both inputs.py and input_backup.py and store both results in the log')
    args = parser.parse_args()
    exit(run_tests(all_files=args.all))
