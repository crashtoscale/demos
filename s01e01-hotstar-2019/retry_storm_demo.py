# Our demo (Crash to Scale S01E01): what happens when 20,000 phones all fail at once
# and the server can serve 2,000 requests a second. Our own numbers, not Hotstar's.
import random
CLIENTS, CAPACITY, SECONDS = 20_000, 2_000, 40

def run(next_wait, seed=7):
    random.seed(seed)
    due = {}                       # second -> list of (client, attempt)
    for c in range(CLIENTS):
        due.setdefault(0, []).append((c, 0))
    per_sec, done_at = [], None
    left = CLIENTS
    for t in range(SECONDS):
        batch = due.pop(t, [])
        random.shuffle(batch)
        per_sec.append(len(batch))
        served, failed = batch[:CAPACITY], batch[CAPACITY:]
        left -= len(served)
        for c, a in failed:            # server full: client retries later
            due.setdefault(t + next_wait(a + 1), []).append((c, a + 1))
        if left == 0 and done_at is None:
            done_at = t
    return per_sec, done_at

fixed = lambda attempt: 1                                         # retry after 1 s, always
def backoff_jitter(attempt, base=1, cap=32):                      # exponential backoff + full jitter
    return 1 + int(random.uniform(0, min(cap, base * 2 ** attempt)))

import sys
tty = sys.stdout.isatty()
def paint(s, code): return f"\033[{code}m{s}\033[0m" if tty else s   # colours only in a terminal
print(f"{CLIENTS:,} phones fail at once; server serves {CAPACITY:,}/s")
for name, f in (("fixed 1 s retry", fixed), ("backoff + jitter", backoff_jitter)):
    per, done = run(f)
    hue = "31" if f is fixed else "36"
    print(f"{name:16s} peak {paint(f'{max(per[1:]):,}', hue)}/s  extra retries {paint(f'{sum(per) - CLIENTS:,}', hue)}  done t={done} s")
