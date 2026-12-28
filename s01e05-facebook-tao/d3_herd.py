# OUR DEMO 3: thundering herd on one hot key. 1,000 readers arrive right after the key was deleted.
import threading, time
from common import DB
def run(mode):
    db = DB(delay=0.05); db.write("post:42", "hot post"); db.queries = 0
    cache = {}; lk = threading.Lock(); lease = {"holder": None}; go = threading.Barrier(1000)
    def reader(i):
        go.wait()                           # all 1,000 arrive at the same moment
        while True:
            with lk:
                if "post:42" in cache: return
                if mode == "lease":
                    if lease["holder"] is None: lease["holder"] = i; mine = True
                    else: mine = False
                else: mine = True
            if mine:
                v = db.read("post:42")
                with lk: cache["post:42"] = v
                return
            time.sleep(0.01)                # no token: wait a little, then look at the cache again
    ts = [threading.Thread(target=reader, args=(i,)) for i in range(1000)]
    t = time.perf_counter(); [x.start() for x in ts]; [x.join() for x in ts]
    return db.queries, time.perf_counter() - t
for mode in ("no lease", "lease"):
    q, s = run(mode); print(f"{mode:8}: 1,000 readers -> {q:,} DB queries, all served in {s:.2f} s")
