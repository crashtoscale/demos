# Crash to Scale Deep Dive 2, OUR DEMO 2: 20,000 phones fail at the same moment; the server
# serves 2,000 requests a second. Three retry rules, same crowd. Simulation in 1 s steps (like the episode 1 demo).
# Python 3 standard library only. Run: python3 herd.py
import random

PHONES, PER_SEC, STEP, MAX_T = 20_000, 2_000, 1.0, 300.0
PER_STEP = int(PER_SEC * STEP)

def fixed(attempt):            # wait 1 s, every time
    return 1.0
def backoff(attempt):          # exponential backoff, no jitter: 1, 2, 4, 8, 16, 32 s (cap 32)
    return min(32.0, 1.0 * 2 ** (attempt - 1))
def full_jitter(attempt):      # sleep = random(0, min(cap, base * 2^attempt)), AWS "Full Jitter"
    return random.uniform(0, min(32.0, 1.0 * 2 ** attempt))

def run(wait, seed=7):
    random.seed(seed)
    due = {0: [(p, 0) for p in range(PHONES)]}       # step -> [(phone, attempts so far)]
    per_second, attempts_total, left, done_at = {}, 0, PHONES, None
    steps = int(MAX_T / STEP)
    for s in range(steps):
        batch = due.pop(s, [])
        if not batch:
            continue
        random.shuffle(batch)
        attempts_total += len(batch)
        sec = int(s * STEP)
        per_second[sec] = per_second.get(sec, 0) + len(batch)
        served, failed = batch[:PER_STEP], batch[PER_STEP:]
        left -= len(served)
        if left == 0 and done_at is None:
            done_at = round((s + 1) * STEP, 1)
        for p, a in failed:
            nxt = s + max(1, round(wait(a + 1) / STEP))
            due.setdefault(nxt, []).append((p, a + 1))
    peak_sec = max((v, k) for k, v in per_second.items() if k >= 1)
    return per_second, attempts_total, done_at, peak_sec

for name, f in (("fixed 1 s", fixed), ("backoff, no jitter", backoff), ("backoff + full jitter", full_jitter)):
    per, total, done, (peak, at) = run(f)
    first = " ".join(f"{per.get(t, 0):,}" for t in range(0, 17))
    print(f"{name:22s} requests sent={total:,}  extra (retries)={total - PHONES:,}  peak after t=1 s: {peak:,}/s at t={at} s  all served by t={done} s")
    print(f"{'':22s} requests in each second t=0..16: {first}")
