# OUR DEMO 1: look-aside (cache-aside) cache. Read: cache, on miss DB then set. Write: DB, then DELETE the key.
import time
from common import DB
db = DB(); cache = {}
db.write("likes:42", "10")
def get(k):
    if k in cache: return cache[k], "HIT"
    v = db.read(k); cache[k] = v; return v, "MISS"
def update(k, v):
    db.write(k, v); cache.pop(k, None)      # delete, not update: a delete can be repeated safely
for step in range(1, 4):
    t = time.perf_counter(); v, how = get("likes:42"); ms = (time.perf_counter() - t) * 1000
    print(f"read {step}: {how:4}  {ms:6.3f} ms  -> {v!r}")
update("likes:42", "11")
print("write: like added, DB -> 11, cache key deleted")
for step in range(4, 6):
    t = time.perf_counter(); v, how = get("likes:42"); ms = (time.perf_counter() - t) * 1000
    print(f"read {step}: {how:4}  {ms:6.3f} ms  -> {v!r}")
print("DB queries total:", db.queries)
