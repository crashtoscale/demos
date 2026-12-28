# OUR DEMO 5: TAO-style write path and consistency (model of TAO paper sections 4.4 and 6.1, not Facebook's code).
# Two follower tiers share one leader. A write goes follower -> leader -> MySQL. The follower that sent it is
# updated on the leader's reply; the other follower gets a refill message later (here after 0.8 s).
import threading, time
class Leader:
    def __init__(self): self.db = {"checkin:7/COMMENT": ["Nice view!"]}; self.followers = []
    def write(self, src, key, val, lag):
        self.db[key] = self.db[key] + [val]            # MySQL write (synchronous)
        for f in self.followers:
            if f is not src: threading.Timer(lag, f.refill, (key, list(self.db[key]))).start()
        return list(self.db[key])
class Follower:
    def __init__(self, name, leader): self.name = name; self.leader = leader; self.cache = {}; leader.followers.append(self)
    def read(self, key):
        if key not in self.cache: self.cache[key] = list(self.leader.db[key])
        return self.cache[key]
    def write(self, key, val, lag=0.8): self.cache[key] = self.leader.write(self, key, val, lag)
    def refill(self, key, val): self.cache[key] = val
L = Leader(); A = Follower("tier A", L); B = Follower("tier B", L)
k = "checkin:7/COMMENT"; A.read(k); B.read(k); t0 = time.perf_counter()
A.write(k, "Cathy: wow!")
def show(f): print(f"t={time.perf_counter()-t0:4.1f}s  read from {f.name}: {len(f.read(k))} comments {f.read(k)}")
show(A); show(B); time.sleep(1.0); show(B)
