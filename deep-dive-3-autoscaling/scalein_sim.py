"""Crash to Scale DD3 OUR SIMULATION 2: scale-in too fast.
Start: 50 servers serving 25,000 req/s (500 each = 50% CPU). Innings break: at t=0 load drops to 10,000 req/s
for 120 s, then comes back to 25,000 at t=120 (all at once). Rule B every 15 s: desired = ceil(req/500).
Removing a server is instant; a new one serves 90 s after launch.
 fast : scale in to desired at once.
 stab : scale in only to the highest desired value of the last 300 s (like Kubernetes' scale-down stabilization window).
"""
import math, json, sys
CAP, WARM = 1000, 90
def load(t): return 10000 if 0 <= t < 120 else 25000
def run(mode):
    ready, pending, hist, failed, log = 50, [], [], 0, []
    lowest = 50
    for t in range(-300, 401):
        newly = [p for p in pending if t - p >= WARM]; ready += len(newly); pending = [p for p in pending if t - p < WARM]
        L = load(t); f = max(0, L - ready * CAP)
        if t >= 0: failed += f
        if t % 15 == 0:
            d = math.ceil(L / 500); hist.append((t, d))
            if mode == "stab": d_in = max(v for (tt, v) in hist if tt > t - 300)
            else: d_in = d
            total = ready + len(pending)
            if d > total: pending += [t] * (d - total)
            elif d_in < ready: ready = d_in
            if t >= 0: lowest = min(lowest, ready)
            if t >= 0: log.append(dict(t=t, load=L, ready=ready, warming=len(pending), failed_now=f))
    return dict(mode=mode, failed_total=failed, lowest_servers=lowest, log=log)
out = {m: run(m) for m in ("fast", "stab")}
json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "scalein_output.json", "w"), indent=1)
for m, r in out.items():
    print(m, r["failed_total"], r["lowest_servers"])
    for row in r["log"]:
        if row["t"] in (0, 15, 105, 120, 135, 150, 195, 210, 225): print("   ", row)
