"""Crash to Scale DD3 OUR SIMULATION: why reactive autoscaling is late on a cricket spike.
One server serves 1,000 req/s at 100% CPU. Load beyond total capacity fails.
Spike: 5,000 -> 25,000 req/s over 120 s (t=0..120), then flat till t=400.
Warm-up: a new server serves traffic 90 s after launch (Hotstar talk: ~90 s reaction time).
Policies:
 A cpu   : every 60 s, look at average CPU of the last 60 s, desired = ceil(n * cpu/50) (target 50%).
 B req   : every 15 s, look at current req/s, desired = ceil(req / 500) (500 req/s per server = 50%).
 C pre   : scheduled: 50 servers ready before t=0 (estimated peak 25,000 / 500), plus rule B.
"""
import math, json, sys
CAP, WARM, T = 1000, 90, 400
def load(t):
    if t < 0: return 5000
    if t < 120: return 5000 + 20000 * t / 120
    return 25000
def run(policy):
    ready = 50 if policy == "pre" else 10
    pending = []           # launch times
    cpu_hist = []; log = []; failed = 0; first_new = None; ok_again = None; over = None
    for t in range(0, T + 1):
        newly = [p for p in pending if t - p >= WARM]
        if newly and first_new is None: first_new = t
        ready += len(newly); pending = [p for p in pending if t - p < WARM]
        L = load(t); capn = ready * CAP
        cpu = min(100.0, 100.0 * L / capn); cpu_hist.append(cpu)
        f = max(0, L - capn); failed += f
        if f > 0 and over is None: over = t
        if f == 0 and over is not None and ok_again is None and t > over: ok_again = t
        decide = None
        total = ready + len(pending)
        if policy == "cpu" and t > 0 and t % 60 == 0:
            avg = sum(cpu_hist[-60:]) / 60; decide = math.ceil(ready * avg / 50)
        if policy in ("req", "pre") and t % 15 == 0:
            decide = math.ceil(L / 500)
        if decide and decide > total:
            pending += [t] * (decide - total)
        if t % 15 == 0 or decide:
            log.append(dict(t=t, load=round(L), ready=ready, warming=len(pending), cpu=round(cpu), failed_now=round(f), decide=decide))
    return dict(policy=policy, first_new_server_serving=first_new, overload_start=over, recovered=ok_again,
                failed_total=round(failed), log=log)
def indian(n):   # 1837500 -> 18,37,500
    s = str(int(n)); head, tail = s[:-3], s[-3:]; parts = []
    while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
    return ",".join(([head] if head else []) + parts + [tail]) if len(s) > 3 else s
if len(sys.argv) > 2 and sys.argv[1] == "--policy":   # one policy, one summary line (used in the video demo)
    name = {"A": ("cpu", "CPU, every 60 s", 31), "B": ("req", "req/s, every 15 s", 34), "C": ("pre", "pre-scaled 50", 36)}[sys.argv[2]]
    r = run(name[0]); col = f"\033[{name[2]}m"
    print(f"policy {sys.argv[2]} ({name[1]}): failed = {col}{indian(r['failed_total'])}\033[0m requests")
    sys.exit(0)
out = {p: run(p) for p in ("cpu", "req", "pre")}
json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "sim_output.json", "w"), indent=1)
for p, r in out.items():
    print(p, {k: v for k, v in r.items() if k != "log"})
    for row in r["log"]:
        if row["t"] % 30 == 0 or row["decide"]: print("   ", row)
