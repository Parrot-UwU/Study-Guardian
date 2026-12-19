@echo off
net session >nul 2>&1
if errorlevel 1 (
  echo Right-click install.bat and choose Run as administrator.
  pause
  exit /b 1
)
for /f "delims=" %%i in ('python -c "import sys;print(sys.executable)"') do set PY=%%i
if not defined PY (
  echo Python 3 not found. Install it for all users, tick Add to PATH, then run this again.
  pause
  exit /b 1
)
echo %PY% | find /i "\Users\" >nul
if not errorlevel 1 (
  echo Python is installed for one user only. Reinstall it for all users so the lock can start at boot.
  pause
  exit /b 1
)
set PYW=%PY:python.exe=pythonw.exe%
set APP=C:\Program Files\StudyLock
set DATA=C:\ProgramData\StudyLock
"%PY%" -m pip install --quiet psutil requests
mkdir "%APP%" 2>nul
mkdir "%DATA%" 2>nul
copy /y "%~dp0studylock_service.py" "%APP%\" >nul
copy /y "%~dp0studylock_tray.py" "%APP%\" >nul
copy /y "%~dp0studylock_setup.py" "%APP%\" >nul
copy /y "%~dp0studylock_watch.py" "%APP%\" >nul
icacls "%DATA%" /inheritance:r /grant:r "SYSTEM:(OI)(CI)F" "Administrators:(OI)(CI)F" "Users:(OI)(CI)RX" >nul
"%PY%" "%APP%\studylock_setup.py"
schtasks /create /f /tn StudyLockService /sc onstart /ru SYSTEM /rl HIGHEST /tr "\"%PYW%\" \"%APP%\studylock_service.py\"" >nul
reg add HKLM\Software\Microsoft\Windows\CurrentVersion\Run /v StudyLockTray /t REG_SZ /d "\"%PYW%\" \"%APP%\studylock_tray.py\"" /f >nul
schtasks /create /f /tn StudyLockWatch /sc minute /mo 5 /ru SYSTEM /rl HIGHEST /tr "\"%PYW%\" \"%APP%\studylock_watch.py\"" >nul
schtasks /run /tn StudyLockService >nul
start "" "%PYW%" "%APP%\studylock_tray.py"
echo Done. To change locked games later run: "%PY%" "%APP%\studylock_setup.py"
pause
