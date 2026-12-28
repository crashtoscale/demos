# Crash to Scale Ep 1 demo: 20,000 phones fail at once, the server takes 2,000 requests a second.
import random
CLIENTS, CAPACITY = 20_000, 2_000
def run(wait):
    random.seed(7); due = {0: [0] * CLIENTS}; per_sec = []; retries = 0
    for t in range(60):
        batch = due.pop(t, []); random.shuffle(batch); per_sec.append(len(batch))
        for attempt in batch[CAPACITY:]:              # server full: these must retry
            retries += 1
            due.setdefault(t + wait(attempt + 1), []).append(attempt + 1)
    return per_sec, retries
fixed = lambda attempt: 1                             # everyone retries after exactly 1 s
jitter = lambda attempt: 1 + int(random.uniform(0, min(32, 2 ** attempt)))   # exponential backoff + full jitter
for name, f in (("fixed 1 s", fixed), ("backoff + jitter", jitter)):
    per, r = run(f)
    print(f"{name:17s} peak {max(per[1:]):,}/s  retries {r:,}  first 8 s: {per[1:9]}")
