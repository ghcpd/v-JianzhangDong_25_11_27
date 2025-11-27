import os
import sys
import subprocess
from datetime import datetime
from pathlib import Path


def detect_environment():
    platform = sys.platform
    is_windows = platform.startswith("win")
    is_linux = platform.startswith("linux")
    is_darwin = platform.startswith("darwin")

    # Docker detection: /.dockerenv or cgroup hints
    in_docker = Path("/.dockerenv").exists()
    if not in_docker:
        try:
            with open("/proc/1/cgroup", "r", encoding="utf-8") as f:
                content = f.read()
                in_docker = "docker" in content or "containerd" in content
        except Exception:
            in_docker = False

    return {
        "is_windows": is_windows,
        "is_linux": is_linux,
        "is_darwin": is_darwin,
        "in_docker": in_docker,
    }


def main():
    root = Path(__file__).resolve().parent
    logs_dir = root / "logs"
    logs_dir.mkdir(exist_ok=True)
    log_file = logs_dir / "test_run.log"

    env_info = detect_environment()

    if env_info["is_windows"]:
        cmd = ["cmd", "/c", "run_test.bat"]
    else:
        cmd = ["/bin/bash", "run_test.sh"]

    start_ts = datetime.utcnow().isoformat() + "Z"

    with log_file.open("a", encoding="utf-8") as log:
        log.write(f"=== Test run at {start_ts} ===\n")
        log.write(f"Environment: {env_info}\n")
        log.flush()

        proc = subprocess.Popen(
            cmd,
            cwd=root,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )

        # Stream output to console and log
        for line in proc.stdout:
            sys.stdout.write(line)
            log.write(line)
        proc.wait()
        status = proc.returncode

        final_status_line = "TEST PASSED" if status == 0 else "TEST FAILED"
        log.write(final_status_line + "\n")
        log.write("=== End of run ===\n\n")
        log.flush()

    if status == 0:
        print("TEST PASSED")
    else:
        print("TEST FAILED", file=sys.stderr)
    sys.exit(status)


if __name__ == "main":
    # Typo-proof guard
    main()

if __name__ == "__main__":
    main()
