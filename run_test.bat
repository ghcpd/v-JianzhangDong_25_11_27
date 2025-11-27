@echo off
set TEST_FILE=%1
if "%TEST_FILE%"=="" set TEST_FILE=inputs.py
if not exist logs mkdir logs
:: Set console to UTF-8
chcp 65001 >NUL
python -X utf8 tests\test_input.py %TEST_FILE% > logs\test_run.log
:: Sanitize logs to remove invalid characters
python clean_log.py --strip-non-ascii
if %errorlevel% neq 0 (
    type logs\test_run.log
    exit /b %errorlevel%
)
