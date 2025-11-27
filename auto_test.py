#!/usr/bin/env python3
"""
auto_test.py - Automatic test execution script
Detects the current environment and runs appropriate test script
"""

import os
import sys
import subprocess
import platform
from datetime import datetime
from pathlib import Path


def ensure_logs_directory():
    """Create logs directory if it doesn't exist"""
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)
    return logs_dir


def get_timestamp():
    """Get current timestamp for logging"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def detect_environment():
    """
    Detect the current operating environment
    Returns: 'windows', 'linux', 'macos', or 'docker'
    """
    # Check if running in Docker
    if os.path.exists("/.dockerenv") or os.path.exists("/run/.containerenv"):
        return "docker"
    
    # Detect OS
    system = platform.system().lower()
    if system == "windows":
        return "windows"
    elif system == "linux":
        return "linux"
    elif system == "darwin":
        return "macos"
    else:
        return "unknown"


def run_windows_test():
    """Run Windows test script (functional tests)"""
    print(f"[{get_timestamp()}] Running functional security tests...")
    
    try:
        # Run the functional test script with UTF-8 encoding
        result = subprocess.run(
            ["python", "test_vulnerabilities.py"],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            timeout=120
        )
        
        return result.stdout + result.stderr, result.returncode
    except subprocess.TimeoutExpired:
        return "TEST TIMEOUT: Test execution exceeded 120 seconds", 1
    except Exception as e:
        return f"TEST ERROR: {str(e)}", 1


def run_unix_test():
    """Run Unix test script (functional tests)"""
    print(f"[{get_timestamp()}] Running functional security tests...")
    
    try:
        # Run the functional test script
        result = subprocess.run(
            ["python3", "test_vulnerabilities.py"],
            capture_output=True,
            text=True,
            timeout=120
        )
        
        return result.stdout + result.stderr, result.returncode
    except subprocess.TimeoutExpired:
        return "TEST TIMEOUT: Test execution exceeded 120 seconds", 1
    except Exception as e:
        return f"TEST ERROR: {str(e)}", 1


def run_docker_test():
    """Run test in Docker environment"""
    print(f"[{get_timestamp()}] Running Docker test script...")
    
    # In Docker, we can use the Unix test script
    return run_unix_test()


def save_log(content, status):
    """Save test output to log file"""
    logs_dir = ensure_logs_directory()
    log_file = logs_dir / "test_run.log"
    
    with open(log_file, "w", encoding="utf-8") as f:
        f.write(f"=" * 70 + "\n")
        f.write(f"Security Test Execution Log\n")
        f.write(f"Timestamp: {get_timestamp()}\n")
        f.write(f"Environment: {detect_environment()}\n")
        f.write(f"=" * 70 + "\n\n")
        f.write(content)
        f.write(f"\n\n" + "=" * 70 + "\n")
        f.write(f"Final Status: {status}\n")
        f.write(f"=" * 70 + "\n")
    
    print(f"\n[{get_timestamp()}] Log saved to: {log_file}")


def main():
    """Main execution function"""
    print("=" * 70)
    print("Automatic Security Test Execution")
    print("=" * 70)
    
    # Ensure logs directory exists
    ensure_logs_directory()
    
    # Detect environment
    env = detect_environment()
    print(f"\n[{get_timestamp()}] Detected environment: {env.upper()}")
    
    # Run appropriate test
    output = ""
    return_code = 1
    
    if env == "windows":
        output, return_code = run_windows_test()
    elif env in ["linux", "macos"]:
        output, return_code = run_unix_test()
    elif env == "docker":
        output, return_code = run_docker_test()
    else:
        output = f"ERROR: Unsupported environment: {env}"
        return_code = 1
    
    # Determine final status
    if return_code == 0:
        status = "TEST PASSED"
        print(f"\n✓ {status}")
    else:
        status = "TEST FAILED"
        print(f"\n✗ {status}")
    
    # Save log
    save_log(output, status)
    
    # Print summary
    print("\n" + "=" * 70)
    print("Test Execution Summary")
    print("=" * 70)
    print(f"Environment: {env.upper()}")
    print(f"Status: {status}")
    print(f"Log location: logs/test_run.log")
    print("=" * 70)
    
    # Exit with appropriate code
    sys.exit(return_code)


if __name__ == "__main__":
    main()
