@echo off
set LOCAL_DIR=%~dp0
set TESTS=inputs.py input_backup.py
if not exist logs mkdir logs
chcp 65001 >NUL
:: Reset log
> logs\test_run.log (
  echo.
)
for %%f in (%TESTS%) do (
  echo ==== TEST START: %%f ==== >> logs\test_run.log
  python -X utf8 tests\test_input.py %%f >> logs\test_run.log
  echo ==== TEST END: %%f ==== >> logs\test_run.log
  echo. >> logs\test_run.log
)
:: Sanitize logs to remove invalid characters
python clean_log.py --strip-non-ascii
exit /b 0
