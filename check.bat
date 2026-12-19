@echo off
echo ===== 1. Is the lock service task installed and running? =====
schtasks /query /tn StudyLockService /fo list /v | findstr /i "Status Result Run"
echo.
echo ===== 2. Is the lock program running? (look for pythonw.exe) =====
tasklist /fi "imagename eq pythonw.exe"
echo.
echo ===== 3. What does the service report? =====
type "C:\ProgramData\StudyLock\status.json"
echo.
echo.
echo ===== 4. Locked games and site address =====
python -c "import json;c=json.load(open(r'C:\ProgramData\StudyLock\config.json'));print('games:',c.get('games'));print('server:',c.get('server'))"
echo.
echo ===== 5. Can this PC reach the site and what is the balance? =====
python -c "import json,requests;c=json.load(open(r'C:\ProgramData\StudyLock\config.json'));r=requests.post(c['server'].rstrip('/')+'/api/device',json={'key':c['key'],'used_seconds':0},timeout=15);print(r.status_code,r.text)"
echo.
pause
