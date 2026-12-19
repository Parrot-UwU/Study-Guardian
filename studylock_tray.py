"""Small always-on-top window showing play time left, with 5 and 1 minute warnings."""
import json, os, time
import tkinter as tk
from tkinter import messagebox

DIR = r"C:\ProgramData\StudyLock"
root = tk.Tk()
root.title("Study Lock")
root.attributes("-topmost", True)
root.resizable(False, False)
root.geometry("+20+20")
lbl = tk.Label(root, font=("Segoe UI", 13), padx=14, pady=10)
lbl.pack()
warned = set()
reminded = {}


def warn(t):
    messagebox.showwarning("Study Lock", f"{t} minute{'s' if t > 1 else ''} of play time left. Save your game.")


def tick():
    try:
        with open(os.path.join(DIR, "status.json")) as f:
            s = json.load(f)
        left = s["seconds_left"]
        if time.time() - s["ts"] > 30:
            txt = "Study Lock is not running"
        elif s["offline"]:
            txt = "No internet: games are locked"
        elif left <= 0:
            txt = "No play time. Study to earn more."
        else:
            txt = f"Play time left: {left // 60} min"
        if s["running"] and left > 0:
            for t in (5, 1):
                if left <= t * 60 and t not in warned:
                    warned.add(t)
                    root.after(10, warn, t)
        if left > 300:
            warned.clear()
        day = time.strftime("%Y-%m-%d")
        if s.get("earned_minutes") == 0 and time.localtime().tm_hour >= 17 and day not in reminded:
            reminded[day] = 1
            root.after(10, lambda: messagebox.showinfo("Study Lock", "No study done today yet. Upload your work to earn play time."))
    except Exception:
        txt = "Study Lock is not running"
    lbl.config(text=txt)
    root.after(2000, tick)


tick()
root.mainloop()
