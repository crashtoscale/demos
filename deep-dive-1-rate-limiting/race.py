# OUR DEMO: why the counter must be atomic. 50 requests arrive at the same moment, limit 10.
import os, threading, redis
LIMIT, N = 10, 50

def run(mode):
    r = redis.Redis(host=os.environ.get("REDIS_HOST", "localhost"), port=int(os.environ.get("REDIS_PORT", "6379")), decode_responses=True); r.delete("rl:race")
    allowed = []; gate = threading.Barrier(N)
    def one():
        c = redis.Redis(host=os.environ.get("REDIS_HOST", "localhost"), port=int(os.environ.get("REDIS_PORT", "6379")), decode_responses=True)
        gate.wait()                                   # everyone starts together
        if mode == "naive":                           # read, then write: two steps
            n = int(c.get("rl:race") or 0)
            if n < LIMIT:
                c.set("rl:race", n + 1); allowed.append(1)
        else:                                         # one atomic step
            if c.incr("rl:race") <= LIMIT: allowed.append(1)
    ts = [threading.Thread(target=one) for _ in range(N)]
    [t.start() for t in ts]; [t.join() for t in ts]
    return len(allowed), r.get("rl:race")

for mode in ("naive", "atomic"):
    for trial in range(3):
        a, final = run(mode)
        print(f"{'GET then SET' if mode == 'naive' else 'INCR (atomic)':13s} | trial {trial+1}: allowed {a:2d} of {N} (limit {LIMIT}), counter ends at {final}")
