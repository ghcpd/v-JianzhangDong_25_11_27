import os
import shutil
import subprocess
import sys
from datetime import datetime


def run_and_capture(source_file, out_file):
    if not os.path.exists(source_file):
        raise FileNotFoundError(source_file)
    if os.path.exists("inputs.py"):
        shutil.copyfile("inputs.py", "inputs_saved.py")
    shutil.copyfile(source_file, "inputs.py")
    cmd = [sys.executable, "tests/test_suite.py"]
    print(f"Running tests for {source_file}")
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    out, _ = proc.communicate()
    rc = proc.returncode
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(out)
        f.write(f"\nExit code: {rc}\n")
    print(f"Saved log to {out_file}")
    if os.path.exists("inputs_saved.py"):
        shutil.copyfile("inputs_saved.py", "inputs.py")
        os.remove("inputs_saved.py")
    return rc


def main():
    os.makedirs("logs", exist_ok=True)
    rc_vuln = run_and_capture("input_backup.py", "logs/vulnerable_test_run.log")
    rc_patch = run_and_capture("inputs.py", "logs/patched_test_run.log")
    print("Finished. rc_vuln={}, rc_patch={}".format(rc_vuln, rc_patch))


if __name__ == "__main__":
    main()
