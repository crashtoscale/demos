# OUR DEMO: fixed-window counter in Redis (INCR + EXPIRE). Limit 10 requests per 10-second window for user 42.
import os, time, redis
r = redis.Redis(host=os.environ.get("REDIS_HOST", "localhost"), port=int(os.environ.get("REDIS_PORT", "6379")), decode_responses=True)
LIMIT, WINDOW = 10, 10

def allow(user):
    window = int(time.time() // WINDOW)          # which 10-second box are we in?
    key = f"rl:{user}:{window}"
    count = r.incr(key)                          # +1, atomic in Redis
    if count == 1:
        r.expire(key, WINDOW)                    # the box deletes itself later
    return count <= LIMIT, count

r.delete(*r.keys("rl:user42:*") or ["rl:none"])          # clear only this demo's keys
print("Part 1: 12 requests in a row")
for i in range(1, 13):
    ok, n = allow("user42")
    print(f"  request {i:2d}: count={n:2d} ->", "200 OK" if ok else "429 Too Many Requests")

print("Part 2: the boundary problem")
r.delete(*r.keys("rl:user42:*") or ["rl:none"])          # clear only this demo's keys
now = time.time(); edge = (now // WINDOW + 1) * WINDOW
time.sleep(edge - now - 0.5)                     # wait until 0.5 s before the box changes
t0 = time.time(); a = sum(allow("user42")[0] for _ in range(10))
time.sleep(edge + 0.3 - time.time())             # 0.3 s after the box changed
b = sum(allow("user42")[0] for _ in range(10)); t1 = time.time()
print(f"  10 sent at {t0 % WINDOW:.1f} s of the old box: {a} allowed")
print(f"  10 sent at {(t1 % WINDOW):.1f} s of the new box: {b} allowed")
print(f"  {a + b} requests allowed in {t1 - t0:.1f} seconds, though the limit is {LIMIT} per {WINDOW} s")
