@echo off
net session >nul 2>&1
if errorlevel 1 (
  powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
  exit /b
)
for /f "delims=" %%i in ('python -c "import sys;print(sys.executable)"') do set PY=%%i
if not defined PY (
  echo Python was not found. Install Python 3 for all users and tick Add to PATH.
  pause
  exit /b 1
)
"%PY%" -m pip install --quiet psutil requests
if not exist "C:\Program Files\StudyLock" mkdir "C:\Program Files\StudyLock"
copy /y "%~dp0studylock_setup.py" "C:\Program Files\StudyLock\" >nul
"%PY%" "C:\Program Files\StudyLock\studylock_setup.py"
echo.
echo Finished. If an error popup appeared, send its text to Claude.
pause
