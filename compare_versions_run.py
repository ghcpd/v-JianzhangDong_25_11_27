import os
import shutil
import subprocess
import sys
from datetime import datetime


def run_tests_for_version(source_file):
    if not os.path.exists(source_file):
        raise FileNotFoundError(source_file)

    # Save a current backup of inputs.py
    if os.path.exists("inputs.py"):
        shutil.copyfile("inputs.py", "inputs_patch_backup.py")

    shutil.copyfile(source_file, "inputs.py")

    cmd = [sys.executable, "tests/test_suite.py"]
    start_time = datetime.utcnow().isoformat() + "Z"
    print(f"[{start_time}] Running tests for {source_file}")
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    out = proc.stdout
    rc = proc.returncode
    print(out)
    print(f"Exit code: {rc}")

    # restore patched
    if os.path.exists("inputs_patch_backup.py"):
        shutil.copyfile("inputs_patch_backup.py", "inputs.py")
        os.remove("inputs_patch_backup.py")
    return rc, out


def main():
    print("Starting comparison run...\n")
    rc_v, out_v = run_tests_for_version("input_backup.py")
    rc_p, out_p = run_tests_for_version("inputs.py")

    print("--- Summary ---")
    print(f"Vulnerable rc: {rc_v} | Patched rc: {rc_p}")
    if rc_v == 0:
        print("NOTE: Vulnerable version unexpectedly passed tests.")
    if rc_p != 0:
        print("NOTE: Patched version unexpectedly failed tests.")
    if rc_v != 0 and rc_p == 0:
        print("SUCCESS: Vulnerable failed and patched passed as expected.")
    else:
        print("RESULTS: Check logs for details.")


if __name__ == '__main__':
    main()
