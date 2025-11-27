import os
import shutil
import subprocess
import sys
from datetime import datetime


def run_tests_for_version(source_file, out_log):
    """Copy the source_file to inputs.py, run the test suite, capture output and return code."""
    if not os.path.exists(source_file):
        raise FileNotFoundError(source_file)

    # Backup current inputs.py if exists
    if os.path.exists("inputs.py"):
        shutil.copyfile("inputs.py", "inputs_patch_backup.py")

    shutil.copyfile(source_file, "inputs.py")

    cmd = [sys.executable, "tests/test_suite.py"]
    start_time = datetime.utcnow().isoformat() + "Z"
    with open(out_log, "w", encoding="utf-8") as f:
        f.write(f"[{start_time}] Running tests for {source_file}\n")
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        out, _ = proc.communicate()
        f.write(out)
        f.write(f"\nExit code: {proc.returncode}\n")
    elapsed = datetime.utcnow().isoformat() + "Z"
    with open(out_log, "a", encoding="utf-8") as f:
        f.write(f"[{elapsed}] Completed tests for {source_file}\n")
    # Restore patched inputs if it was backed up
    if os.path.exists("inputs_patch_backup.py"):
        shutil.copyfile("inputs_patch_backup.py", "inputs.py")
        os.remove("inputs_patch_backup.py")
    return proc.returncode


def main():
    logs_dir = os.path.abspath("logs")
    os.makedirs(logs_dir, exist_ok=True)

    vulnerable_log = os.path.join(logs_dir, "vulnerable_test_run.log")
    patched_log = os.path.join(logs_dir, "patched_test_run.log")

    print("Running tests against input_backup.py (vulnerable)")
    rc_vuln = run_tests_for_version("input_backup.py", vulnerable_log)

    print("Running tests against inputs.py (patched)")
    rc_patch = run_tests_for_version("inputs.py", patched_log)

    summary = {
        "vulnerable_exit_code": rc_vuln,
        "patched_exit_code": rc_patch,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
    summary_log = os.path.join(logs_dir, "compare_summary.log")
    with open(summary_log, "w", encoding="utf-8") as f:
        f.write(str(summary) + "\n")

    print("Comparison complete. Logs:")
    print(" - Vulnerable test log:", vulnerable_log)
    print(" - Patched test log:", patched_log)
    print(" - Summary:", summary_log)

    # Return non-zero if patched fails or vulnerable passes
    if rc_patch != 0 or rc_vuln == 0:
        print("Unexpected result (patched failed or vulnerable passed). Check logs")
        sys.exit(1)
    print("Success: Vulnerable failed tests and patched passed tests as expected.")
    sys.exit(0)


if __name__ == "__main__":
    main()
