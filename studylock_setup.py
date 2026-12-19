"""Parent setup: first run asks for site address, key and PIN. Later runs ask the PIN, then let you pick games to lock."""
import ctypes, hashlib, json, os, secrets, sys, traceback

DIR = r"C:\ProgramData\StudyLock"
CFG = os.path.join(DIR, "config.json")


def h(pin, salt):
    return hashlib.sha256((salt + pin).encode()).hexdigest()


def main():
    import tkinter as tk
    from tkinter import messagebox, simpledialog
    import psutil

    def candidates():
        win = os.environ.get("SystemRoot", r"C:\Windows").lower()
        out = set()
        for p in psutil.process_iter(["name", "exe"]):
            e = (p.info["exe"] or "").lower()
            if p.info["name"] and e and not e.startswith(win):
                out.add(p.info["name"].lower())
        return out

    os.makedirs(DIR, exist_ok=True)
    cfg = json.load(open(CFG)) if os.path.exists(CFG) else {}
    root = tk.Tk()
    root.withdraw()

    if not cfg.get("pin_hash"):
        server = simpledialog.askstring("Setup", "Your Netlify site address (https://...):", parent=root)
        key = simpledialog.askstring("Setup", "Your brother's secret key:", parent=root)
        pin = simpledialog.askstring("Setup", "Choose a parent PIN:", show="*", parent=root)
        if not (server and key and pin):
            sys.exit()
        salt = secrets.token_hex(8)
        cfg.update(server=server.strip(), key=key.strip(), pin_salt=salt, pin_hash=h(pin, salt), games=[], offline_grace_min=10)
    else:
        pin = simpledialog.askstring("Parent PIN", "Enter PIN:", show="*", parent=root)
        if not pin or h(pin, cfg["pin_salt"]) != cfg["pin_hash"]:
            messagebox.showerror("Study Lock", "Wrong PIN.")
            sys.exit()

    names = sorted(candidates() | set(cfg.get("games", [])))
    root.deiconify()
    root.title("Pick games to lock")
    root.attributes("-topmost", True)
    tk.Label(root, text="Start the game first so it shows up here.\nSelect every program that should be locked.", padx=10, pady=8).pack()
    lb = tk.Listbox(root, selectmode=tk.MULTIPLE, width=50, height=22)
    lb.pack(padx=10)
    for i, n in enumerate(names):
        lb.insert(tk.END, n)
        if n in cfg.get("games", []):
            lb.selection_set(i)

    def save():
        cfg["games"] = [names[i] for i in lb.curselection()]
        with open(CFG, "w") as f:
            json.dump(cfg, f, indent=2)
        messagebox.showinfo("Study Lock", "Saved. Changes apply within a minute.")
        root.destroy()

    tk.Button(root, text="Save", command=save, padx=20, pady=6).pack(pady=10)
    root.mainloop()


if __name__ == "__main__":
    try:
        if not ctypes.windll.shell32.IsUserAnAdmin():   # saving the config needs admin rights
            ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(f'"{a}"' for a in sys.argv), None, 1)
            sys.exit()
        main()
    except SystemExit:
        raise
    except BaseException:
        msg = traceback.format_exc()
        try:
            os.makedirs(DIR, exist_ok=True)
            open(os.path.join(DIR, "setup_error.log"), "w").write(msg)
        except Exception:
            pass
        ctypes.windll.user32.MessageBoxW(0, msg[-1500:], "Study Lock setup error", 0x10)
