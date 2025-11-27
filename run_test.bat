@echo off
setlocal
set "ROOT_DIR=%~dp0"
cd /d "%ROOT_DIR%"

set "USE_ORIGINAL=%USE_ORIGINAL%"
set "TMP_BACKUP=inputs_secure.tmp"

if /I "%USE_ORIGINAL%"=="true" (
  echo [run_test] Using original input_backup.py for tests 1>&2
  copy /Y inputs.py "%TMP_BACKUP%" >nul
  copy /Y input_backup.py inputs.py >nul
)

REM Fail fast if vulnerable patterns are present
python -c "from pathlib import Path;patterns=['os.system(','eval(','debug=True','sk_live_','password123','my_jwt_secret_key','SELECT id, name, email FROM users WHERE name = ''{username}'''];txt=Path('inputs.py').read_text();offs=[p for p in patterns if p in txt];import sys;print(f'[run_test] Vulnerable patterns detected in inputs.py: {offs}') if offs else None;sys.exit(1 if offs else 0)"
if errorlevel 1 (
  goto :restore_and_exit
)

python -m pytest -q
set "STATUS=%ERRORLEVEL%"

if /I "%USE_ORIGINAL%"=="true" (
  if exist "%TMP_BACKUP%" (
    move /Y "%TMP_BACKUP%" inputs.py >nul
  )
)

exit /b %STATUS%

:restore_and_exit
if /I "%USE_ORIGINAL%"=="true" (
  if exist "%TMP_BACKUP%" (
    move /Y "%TMP_BACKUP%" inputs.py >nul
  )
)
exit /b 1
