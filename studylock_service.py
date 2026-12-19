"""Study Lock service. Runs as SYSTEM at boot. Counts play time and closes locked games when time is out."""
import json, msvcrt, os, sys, time
import psutil, requests

DIR = r"C:\ProgramData\StudyLock"
POLL, SYNC_EVERY = 5, 60


def load():
    with open(os.path.join(DIR, "config.json")) as f:
        return json.load(f)


def write_status(d):
    tmp = os.path.join(DIR, "status.tmp")
    with open(tmp, "w") as f:
        json.dump(d, f)
    os.replace(tmp, os.path.join(DIR, "status.json"))


def kill_game(procs):
    for p in procs:
        try:
            for c in p.children(recursive=True):
                c.kill()
            p.kill()
        except psutil.Error:
            pass


def main():
    lock = open(os.path.join(DIR, "service.lock"), "w")   # only one copy may run
    try:
        msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        sys.exit()
    cfg, last_cfg = None, 0
    balance, pending, earned = 0.0, 0.0, None
    last_ok, last_sync, last_tick = 0.0, 0.0, time.time()
    while True:
        now = time.time()
        try:
            if cfg is None or now - last_cfg > 60:
                cfg, last_cfg = load(), now
        except Exception:
            time.sleep(POLL)
            continue

        games = {g.lower() for g in cfg.get("games", [])}
        running = [p for p in psutil.process_iter(["name"]) if (p.info["name"] or "").lower() in games]
        dt = min(now - last_tick, 15)
        last_tick = now
        if running:                      # time only counts while a locked game is running
            balance -= dt
            pending += dt

        if now - last_sync >= SYNC_EVERY:
            last_sync = now
            send = int(pending)
            try:
                r = requests.post(cfg["server"].rstrip("/") + "/api/device",
                                  json={"key": cfg["key"], "used_seconds": send}, timeout=15)
                r.raise_for_status()
                d = r.json()
                pending -= send
                balance = d["balance_seconds"] - pending
                last_ok = now
                earned = d.get("earned_minutes", 0)
            except Exception:
                pass

        offline = now - last_ok > cfg.get("offline_grace_min", 10) * 60
        state = "ok"
        if running:
            if balance <= 0:
                state = "out_of_time"
            elif offline:
                state = "offline"
            if state != "ok":
                kill_game(running)

        write_status({"seconds_left": max(0, int(balance)), "running": bool(running),
                      "state": state, "offline": offline, "earned_minutes": earned, "ts": now})
        time.sleep(POLL)


if __name__ == "__main__":
    main()
