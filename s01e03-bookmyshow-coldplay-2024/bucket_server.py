# Token bucket in front of a "booking" endpoint. OUR EXAMPLE (not BookMyShow's code).
import time, threading, math
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
CAPACITY, RATE = 8, 2.0            # bucket holds 8 tokens, 2 new tokens every second
tokens, last, lock = CAPACITY, time.monotonic(), threading.Lock()
def take():
    global tokens, last
    with lock:
        now = time.monotonic()
        tokens = min(CAPACITY, tokens + (now - last) * RATE); last = now   # refill
        if tokens >= 1:
            tokens -= 1; return True, 0
        return False, math.ceil((1 - tokens) / RATE)                       # seconds until 1 token
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        ok, wait = take()
        if ok:
            self.send_response(200); self.end_headers(); self.wfile.write(b"booking page\n")
        else:
            self.send_response(429); self.send_header("Retry-After", str(wait)); self.end_headers()
    def log_message(self, *a): pass
ThreadingHTTPServer(("127.0.0.1", 8088), H).serve_forever()
