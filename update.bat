@echo off
net session >nul 2>&1
if errorlevel 1 (
  echo Right-click update.bat and choose Run as administrator.
  pause
  exit /b 1
)
for /f "delims=" %%i in ('python -c "import sys;print(sys.executable)"') do set PY=%%i
set PYW=%PY:python.exe=pythonw.exe%
set APP=C:\Program Files\StudyLock
copy /y "%~dp0studylock_service.py" "%APP%\" >nul
copy /y "%~dp0studylock_tray.py" "%APP%\" >nul
copy /y "%~dp0studylock_setup.py" "%APP%\" >nul
copy /y "%~dp0studylock_watch.py" "%APP%\" >nul
schtasks /create /f /tn StudyLockWatch /sc minute /mo 5 /ru SYSTEM /rl HIGHEST /tr "\"%PYW%\" \"%APP%\studylock_watch.py\"" >nul
schtasks /end /tn StudyLockService >nul 2>&1
taskkill /f /im pythonw.exe >nul 2>&1
schtasks /run /tn StudyLockService >nul
start "" "%PYW%" "%APP%\studylock_tray.py"
echo Updated and restarted.
pause
