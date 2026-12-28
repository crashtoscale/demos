# OUR DEMO: bucket holds 10 tokens, 2 new tokens every second, one token per request.
import time, redis
r = redis.Redis(port=6390, decode_responses=True); r.delete("tb:user42")
script = r.register_script(open("token_bucket.lua").read())
CAP, RATE = 10, 2
def ask(): return script(keys=["tb:user42"], args=[CAP, RATE, time.time()])

print("t=0 s: a burst of 20 requests")
res = [ask() for _ in range(20)]
print(f"  allowed {sum(a for a, _ in res)}, rejected {sum(1 - a for a, _ in res)}, tokens left {float(res[-1][1]):.1f}")
time.sleep(3)
print("t=3 s: 10 more requests")
res = [ask() for _ in range(10)]
print(f"  allowed {sum(a for a, _ in res)}, rejected {sum(1 - a for a, _ in res)}")
print("steady traffic: 1 request every 0.4 s for 6 s (2.5 per second)")
ok = 0
for i in range(15):
    a, _ = ask(); ok += a; time.sleep(0.4)
print(f"  allowed {ok} of 15")
