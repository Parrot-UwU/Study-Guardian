"""Watchdog, runs every 5 minutes as SYSTEM: restarts the lock service if it was stopped and alerts the parent."""
import json, os, subprocess, sys, time
import psutil, requests

DIR = r"C:\ProgramData\StudyLock"
APP = r"C:\Program Files\StudyLock\studylock_service.py"

if time.time() - psutil.boot_time() < 240:   # give the boot-time task a chance to start the service
    sys.exit()
for p in psutil.process_iter(["cmdline"]):
    if APP.lower() in " ".join(p.info["cmdline"] or []).lower():
        sys.exit()                           # service is running, all good
subprocess.Popen([sys.executable.replace("python.exe", "pythonw.exe"), APP], creationflags=0x00000008)
try:
    c = json.load(open(os.path.join(DIR, "config.json")))
    requests.post(c["server"].rstrip("/") + "/api/device", json={"key": c["key"], "used_seconds": 0, "tamper": True}, timeout=15)
except Exception:
    pass
