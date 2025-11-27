import os
import sys
import platform
import subprocess
from datetime import datetime


def run_cmd(cmd, shell=False):
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, shell=shell)
    out, _ = proc.communicate()
    return proc.returncode, out.decode()


def main():
    logs_dir = os.path.abspath("logs")
    os.makedirs(logs_dir, exist_ok=True)
    logfile = os.path.join(logs_dir, "test_run.log")

    with open(logfile, "a", encoding="utf-8") as f:
        ts = datetime.utcnow().isoformat() + "Z"
        f.write(f"\n[{ts}] Starting auto_test\n")

    system = platform.system()
    if system == "Windows":
        cmd = ["cmd.exe", "/c", "run_test.bat"]
    else:
        cmd = ["bash", "run_test.sh"]

    rc, output = run_cmd(cmd)
    with open(logfile, "a", encoding="utf-8") as f:
        f.write(output)
        ts = datetime.utcnow().isoformat() + "Z"
        status = "TEST PASSED" if rc == 0 else "TEST FAILED"
        f.write(f"\n[{ts}] {status}\n")

    print(output)
    if rc == 0:
        print("TEST PASSED")
    else:
        print("TEST FAILED")
    return rc


if __name__ == "__main__":
    sys.exit(main())
