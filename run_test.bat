@echo off
python static_checks.py
if %ERRORLEVEL% neq 0 (
  echo Test FAILED
  exit /b %ERRORLEVEL%
)

echo run_test.bat completed successfully
