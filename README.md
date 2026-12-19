# Study Guardian (Study Lock client)

A Windows parental-control client that locks chosen games until study time is earned. A parent picks the games and sets a PIN; the lock enforces it.

> This repository is the **PC client only**. It talks to a small web service you host yourself (for example on Netlify) that holds the time balance.

## How it works
1. **Setup** (`studylock_setup.py`, run once as admin): enter your server address, the child's key and a parent PIN (stored as a salted SHA-256 hash). Then tick the games to lock.
2. **Service** (`studylock_service.py`) starts at boot as SYSTEM, counts play time while a locked game is running and syncs usage with the server every minute.
3. When the balance reaches zero, or the server cannot be reached for longer than the offline grace period, the game processes are closed.
4. **Tray app** shows remaining time; a watcher restarts the service if it stops.

## Install
Install Python 3 **for all users** (tick "Add to PATH"), then:
```
pip install -r requirements.txt
install.bat      (run as administrator)
```
Other scripts: `change_games.bat`, `check.bat`, `update.bat`, `uninstall.bat`.

## Tech
Python, psutil, requests, Tkinter, Windows services and permissions (`icacls`).

## Privacy and security
No keys are stored in this repository. Your server address and key are saved only on the PC in `C:\ProgramData\StudyLock\config.json`.

## About
Built by **Ansh**, founder of [Ansh Infotech](https://anshinfotech.odoo.com), a laptop and PC repair shop in Ghaziabad. I design the product, test it on real devices and make the decisions; AI coding tools help me write the code.

<!-- CHECK: draft text, edit so it is true for you -->
## Why I built it
To make screen-time rules automatic and fair: homework done, game time earned.

## Disclaimer
This project is provided "as is", without warranty of any kind. It is made by an individual for learning and personal use. If anything goes wrong, including bugs, data loss, device or account problems, or misuse, the author is not responsible. Use it at your own risk and keep backups of anything important.
