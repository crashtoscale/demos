# OUR DEMO: sliding window counter (the two-counter estimate Cloudflare described in 2017).
# estimate = previous_box_count * (part of previous box still inside the last WINDOW seconds) + current_box_count
import os, time, redis
r = redis.Redis(host=os.environ.get("REDIS_HOST", "localhost"), port=int(os.environ.get("REDIS_PORT", "6379")), decode_responses=True)
LIMIT, WINDOW = 10, 10

def allow(user):
    now = time.time(); box = int(now // WINDOW); into = now % WINDOW
    prev = int(r.get(f"sw:{user}:{box-1}") or 0)
    cur = int(r.get(f"sw:{user}:{box}") or 0)
    est = prev * (WINDOW - into) / WINDOW + cur
    if est + 1 > LIMIT:
        return False, est
    p = r.pipeline(); p.incr(f"sw:{user}:{box}"); p.expire(f"sw:{user}:{box}", 2 * WINDOW); p.execute()
    return True, est + 1

print("Cloudflare's own example (50 per minute): 42 last minute, 18 this minute, 15 s into it")
print(f"  estimate = 42 x (60-15)/60 + 18 = {42*(60-15)/60 + 18}")
r.delete(*r.keys("sw:user42:*") or ["sw:none"])          # clear only this demo's keys
now = time.time(); edge = (now // WINDOW + 1) * WINDOW
time.sleep(edge - now - 0.5)
a = sum(allow("user42")[0] for _ in range(10))
time.sleep(edge + 0.3 - time.time())
res = [allow("user42") for _ in range(10)]
b = sum(x[0] for x in res)
print("Same boundary test as the fixed window:")
print(f"  10 sent just before the box changed: {a} allowed")
print(f"  10 sent just after: {b} allowed (estimate was {res[0][1]:.1f} of {LIMIT})")
time.sleep(5)
res = [allow("user42") for _ in range(10)]
print(f"  5 s later: {sum(x[0] for x in res)} of 10 allowed (old box now counts about half)")
