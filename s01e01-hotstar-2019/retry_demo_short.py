# Short version of retry_storm_demo.py (the one in the video description). Same output. Run: python3 retry_demo_short.py
import random
CLIENTS, CAPACITY = 20_000, 2_000
def run(wait):
    random.seed(7); due = {0: [0] * CLIENTS}; per, left, done = [], CLIENTS, None
    for t in range(40):
        b = due.pop(t, []); random.shuffle(b); per.append(len(b)); left -= len(b[:CAPACITY])
        for a in b[CAPACITY:]: due.setdefault(t + wait(a + 1), []).append(a + 1)
        if left == 0 and done is None: done = t
    return per, done
fixed = lambda a: 1
jitter = lambda a: 1 + int(random.uniform(0, min(32, 2 ** a)))
print(f"{CLIENTS:,} phones fail at once; server serves {CAPACITY:,}/s")
for name, f in (("fixed 1 s retry", fixed), ("backoff + jitter", jitter)):
    per, done = run(f)
    print(f"{name:16s} peak {max(per[1:]):,}/s  extra retries {sum(per) - CLIENTS:,}  done t={done} s")
