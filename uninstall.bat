@echo off
net session >nul 2>&1
if errorlevel 1 (
  echo Run as administrator.
  pause
  exit /b 1
)
schtasks /end /tn StudyLockService >nul 2>&1
schtasks /delete /f /tn StudyLockService >nul 2>&1
schtasks /delete /f /tn StudyLockWatch >nul 2>&1
reg delete HKLM\Software\Microsoft\Windows\CurrentVersion\Run /v StudyLockTray /f >nul 2>&1
taskkill /f /im pythonw.exe >nul 2>&1
rmdir /s /q "C:\Program Files\StudyLock" "C:\ProgramData\StudyLock"
echo Removed.
pause
