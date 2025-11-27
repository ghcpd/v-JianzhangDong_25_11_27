#!/usr/bin/env python3
"""
Automatic Test Execution Script
This script detects the current environment and runs the appropriate test script.
Logs are saved to logs/test_run.log with timestamps and final status.
"""

import os
import sys
import subprocess
import platform
from datetime import datetime
from pathlib import Path


def detect_environment():
    """Detect the current operating system and environment"""
    system = platform.system()
    
    # Check if running in Docker
    if os.path.exists('/.dockerenv'):
        return 'docker'
    
    # Check OS
    if system == 'Windows':
        return 'windows'
    elif system in ['Linux', 'Darwin']:  # Darwin is macOS
        return 'linux'
    else:
        return 'unknown'


def create_logs_directory():
    """Create logs directory if it doesn't exist"""
    logs_dir = Path('logs')
    logs_dir.mkdir(exist_ok=True)
    return logs_dir / 'test_run.log'


def run_test_script(env_type, log_file):
    """Run the appropriate test script based on environment"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Write header to log file
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(f"\n{'='*60}\n")
        f.write(f"Test Run Started: {timestamp}\n")
        f.write(f"Environment: {env_type}\n")
        f.write(f"{'='*60}\n\n")
    
    print(f"[{timestamp}] Starting security test...")
    print(f"Detected environment: {env_type}")
    print(f"Log file: {log_file}")
    print()
    
    try:
        if env_type == 'windows':
            # Run Windows batch script
            test_script = 'run_test.bat'
            result = subprocess.run(
                [test_script],
                shell=True,
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace'
            )
        elif env_type in ['linux', 'docker']:
            # Run bash script
            test_script = 'run_test.sh'
            
            # Make script executable
            os.chmod(test_script, 0o755)
            
            result = subprocess.run(
                ['bash', test_script],
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace'
            )
        else:
            raise RuntimeError(f"Unsupported environment: {env_type}")
        
        # Write output to log file
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write("STDOUT:\n")
            f.write(result.stdout)
            f.write("\n\nSTDERR:\n")
            f.write(result.stderr)
            f.write("\n\n")
        
        # Print output to console
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr, file=sys.stderr)
        
        # Determine test status
        if result.returncode == 0:
            status = "TEST PASSED"
            print(f"\n✓ {status}")
        else:
            status = "TEST FAILED"
            print(f"\n✗ {status}")
        
        # Write final status to log
        end_timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"{'='*60}\n")
            f.write(f"Test Run Completed: {end_timestamp}\n")
            f.write(f"Exit Code: {result.returncode}\n")
            f.write(f"Final Status: {status}\n")
            f.write(f"{'='*60}\n")
        
        return result.returncode
        
    except Exception as e:
        error_msg = f"Error running test script: {str(e)}"
        print(error_msg, file=sys.stderr)
        
        # Write error to log
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"\nERROR: {error_msg}\n")
            f.write(f"Final Status: TEST FAILED\n")
            f.write(f"{'='*60}\n")
        
        return 1


def main():
    """Main entry point"""
    print("="*60)
    print("Automatic Security Test Runner")
    print("="*60)
    print()
    
    # Detect environment
    env_type = detect_environment()
    
    if env_type == 'unknown':
        print("Error: Could not detect environment", file=sys.stderr)
        print("Supported environments: Windows, Linux, macOS, Docker", file=sys.stderr)
        sys.exit(1)
    
    # Create logs directory and get log file path
    log_file = create_logs_directory()
    
    # Run tests
    exit_code = run_test_script(env_type, log_file)
    
    print()
    print("="*60)
    print(f"Log saved to: {log_file}")
    print("="*60)
    
    sys.exit(exit_code)


if __name__ == '__main__':
    main()
