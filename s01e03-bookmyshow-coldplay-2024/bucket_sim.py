# Token bucket, second by second. OUR SIMULATION (not BookMyShow's numbers).
# Bucket holds 8 tokens and gets 2 new tokens every second. Each request takes one token or gets HTTP 429.
CAP, RATE = 8, 2
arrivals = [20, 6, 6, 1, 0, 3]          # requests arriving in second 0..5
tokens = CAP
print(f"{'sec':>3} {'arrive':>6} {'tokens':>6} {'200 OK':>6} {'429':>4} {'left':>4}")
for s, n in enumerate(arrivals):
    if s: tokens = min(CAP, tokens + RATE)       # refill at the start of each second
    start = tokens; ok = min(n, tokens); tokens -= ok
    print(f"{s:>3} {n:>6} {start:>6} {ok:>6} {n-ok:>4} {tokens:>4}")
