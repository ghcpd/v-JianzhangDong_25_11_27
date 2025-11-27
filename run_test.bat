@echo off
IF NOT EXIST logs mkdir logs
set LOGFILE=logs\test_run.log
python -m pip install -r requirements.txt > %LOGFILE% 2>&1 || echo failed install >> %LOGFILE%
python tests\test_suite.py >> %LOGFILE% 2>&1
IF %ERRORLEVEL% EQU 0 (
    echo TEST PASSED >> %LOGFILE%
    exit /b 0
) ELSE (
    echo TEST FAILED >> %LOGFILE%
    exit /b 1
)
