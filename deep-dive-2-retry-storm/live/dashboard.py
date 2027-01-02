# Live dashboard: reads the server's /stats and the client's numbers once a second.
import json, os, shutil, time, urllib.request, collections, sys

E = "\033["; RST = E + "0m"
BLUE, TEAL, AMBER, ORANGE, GRAY, PAPER = E+"94m", E+"96m", E+"93m", E+"91m", E+"90m", E+"97m"
BOLD = E + "1m"
EIGHTHS = " ▁▂▃▄▅▆▇█"
hist = collections.deque(maxlen=200)
last = None; t0 = time.time()

def bars(values, top, rows, color_of, cap=None):
    """Vertical bar chart, one column per second. Returns a list of lines."""
    lines = []
    for r in range(rows, 0, -1):
        lo, hi = top * (r - 1) / rows, top * r / rows
        row = ""
        for v in values:
            col = color_of(lo)
            if v >= hi:   ch, col = " ", E + str(int(col[2:4]) + 10) + "m"   # full cell: solid background
            elif v > lo:  ch = EIGHTHS[max(1, int((v - lo) / (hi - lo) * 8))]
            elif cap is not None and lo < cap <= hi: ch, col = "┈", GRAY
            else:         ch = " "
            row += RST + col + ch
        if cap is not None and lo < cap <= hi: label = f"{cap:>4} "
        elif r == rows:                        label = f"{top:>4} "
        else:                                  label = "     "
        lines.append(GRAY + label + "│" + row + RST)
    lines.append(GRAY + "     └" + "─" * len(values) + RST)
    return lines

while True:
    try:
        s = json.load(urllib.request.urlopen("http://127.0.0.1:8080/stats", timeout=0.5))
        c = json.load(open("client_stats.json"))
    except Exception:
        time.sleep(0.5); continue
    if last is not None:
        hist.append({"in": s["arrived"] - last["arrived"], "ok": c.get("ok", 0),
                     "queue": s["queue"], "cap": s["cap"], "retries": c.get("retries", 0)})
    last = s
    w, h = shutil.get_terminal_size()
    n = max(10, w - 8)
    vals = list(hist)[-n:]
    vals = [None] * (n - len(vals)) + vals
    inn = [v["in"] if v else 0 for v in vals]
    ok = [v["ok"] if v else 0 for v in vals]
    cur = hist[-1] if hist else {"in": 0, "ok": 0, "queue": 0, "cap": 100, "retries": 0}
    if cur["in"] == 0 and cur["ok"] == 0:
        status = GRAY + BOLD + "WAITING FOR TRAFFIC"
    elif cur["cap"] < 100:
        status = AMBER + BOLD + "DISK SLOW  (40/s)"
    elif cur["ok"] < 40 and cur["in"] > 120:
        status = ORANGE + BOLD + "SERVER FIXED, USERS STILL FAILING"
    elif cur["ok"] >= 70:
        status = TEAL + BOLD + "HEALTHY"
    else:
        status = AMBER + BOLD + "RECOVERING"
    out = [" " + status + RST, ""]
    out.append(f" {PAPER}{BOLD}REQUESTS ARRIVING / s{RST}  {GRAY}server can do 100{RST}")
    out += bars(inn, 250, 8, lambda lo: ORANGE if lo >= 100 else BLUE, cap=100)
    out.append(f"      {BLUE}now {cur['in']:>3}/s{RST}   {GRAY}retries{RST} {AMBER}{cur['retries']:>3}/s{RST}")
    out.append("")
    out.append(f" {PAPER}{BOLD}USERS GETTING AN ANSWER / s{RST}")
    out += bars(ok, 100, 5, lambda lo: TEAL)
    out.append(f"      {TEAL}now {cur['ok']:>3}/s{RST}")
    out.append("")
    q = cur["queue"]
    qc = ORANGE if q > 300 else PAPER
    out.append(f" {GRAY}QUEUE{RST}   {qc}{BOLD}{q:>6,}{RST} {GRAY}waiting{RST}")
    sys.stdout.write("\033[H" + "\n".join(l + "\033[K" for l in out[:h - 1]) + "\033[J")
    sys.stdout.flush()
    time.sleep(1 - (time.time() % 1) + 0.05)
