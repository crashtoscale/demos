# Crash to Scale Deep Dive 2, OUR DEMO 5: a circuit breaker in front of a dead service.
# A real HTTP server on localhost that hangs (it never answers in time). The caller waits 0.5 s per call.
# 30 calls, one every 0.1 s, with and without a breaker (opens after 5 failures in a row, waits 2 s,
# then lets 1 trial call through: half-open). Python 3 standard library only. Run: python3 breaker.py
import threading, time, urllib.request
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

hits = 0
class Slow(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        global hits
        hits += 1
        time.sleep(2)                     # the dependency is stuck
        try:
            self.send_response(200); self.end_headers()
        except Exception:
            pass

srv = ThreadingHTTPServer(("127.0.0.1", 18010), Slow)
threading.Thread(target=srv.serve_forever, daemon=True).start()

def call():
    try:
        urllib.request.urlopen("http://127.0.0.1:18010/", timeout=0.5); return "ok"
    except Exception:
        return "timeout"

class Breaker:
    def __init__(self, threshold=5, cool_off=2.0):
        self.state, self.fails, self.opened_at = "CLOSED", 0, 0.0
        self.threshold, self.cool_off = threshold, cool_off
    def run(self, fn):
        if self.state == "OPEN":
            if time.monotonic() - self.opened_at < self.cool_off:
                return "fail fast"
            self.state = "HALF-OPEN"          # one trial call
        r = fn()
        if r == "ok":
            self.state, self.fails = "CLOSED", 0
        else:
            self.fails += 1
            if self.state == "HALF-OPEN" or self.fails >= self.threshold:
                self.state, self.opened_at = "OPEN", time.monotonic()
        return r

def trial(use_breaker):
    global hits
    hits, b, waited, log = 0, Breaker(), 0.0, []
    t0 = time.monotonic()
    for i in range(30):
        s = time.monotonic()
        r = b.run(call) if use_breaker else call()
        waited += time.monotonic() - s
        log.append(f"{i+1}:{r}" + (f"({b.state})" if use_breaker else ""))
        time.sleep(0.1)
    return hits, waited, time.monotonic() - t0, log

for name, use in (("no breaker", False), ("with breaker", True)):
    h, waited, total, log = trial(use)
    print(f"{name:13s} calls reaching the dead service: {h:2d}   time callers spent waiting: {waited:4.1f} s")
    print("   " + " ".join(log))
srv.shutdown()
