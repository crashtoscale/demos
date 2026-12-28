# OUR DEMO 2: the stale set race, then the same steps with a lease (token) like Facebook's memcache paper.
from common import DB
def run(use_lease):
    db = DB(delay=0); cache = {}; leases = {}; tok = [0]
    db.write("likes:42", "10")
    log = []
    # Step 1: reader A misses
    a_token = None
    if use_lease:
        tok[0] += 1; a_token = tok[0]; leases["likes:42"] = a_token
    log.append("1. A: cache MISS" + (f", gets lease token {a_token}" if use_lease else ""))
    a_val = db.read("likes:42"); log.append(f"2. A: reads DB -> {a_val}  (A is slow, hasn't set yet)")
    # Step 3: writer B updates DB and deletes the key (delete also kills any lease)
    db.write("likes:42", "11"); cache.pop("likes:42", None); leases.pop("likes:42", None)
    log.append("3. B: like added, DB -> 11, cache key deleted" + (", lease cancelled" if use_lease else ""))
    # Step 4: A finally sets the value it read
    if not use_lease or leases.get("likes:42") == a_token:
        cache["likes:42"] = a_val; log.append(f"4. A: SET cache = {a_val}")
    else:
        log.append(f"4. A: SET with token {a_token} REJECTED (lease gone)")
    # Step 5: next reader
    if "likes:42" in cache: log.append(f"5. C: cache HIT -> {cache['likes:42']}   DB says {db.read('likes:42')}")
    else:
        v = db.read("likes:42"); cache["likes:42"] = v; log.append(f"5. C: cache MISS -> DB -> {v}")
    return log
print("WITHOUT lease:"); [print("  " + l) for l in run(False)]
print("WITH lease:");    [print("  " + l) for l in run(True)]
