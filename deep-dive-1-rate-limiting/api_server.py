# OUR DEMO: a tiny ticket API with a token-bucket limiter in front (Python standard library + Redis).
# Each API key gets a bucket of 5 tokens, refilled at 1 token per second.
import os, time, math, redis
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
r = redis.Redis(host=os.environ.get("REDIS_HOST", "localhost"), port=int(os.environ.get("REDIS_PORT", "6379")), decode_responses=True)
bucket = r.register_script(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "token_bucket.lua")).read())
CAP, RATE = 5, 1

class API(BaseHTTPRequestHandler):
    def do_GET(self):
        key = self.headers.get("X-API-Key", self.client_address[0])      # who is asking
        allowed, left = bucket(keys=[f"tb:{key}"], args=[CAP, RATE, time.time()])
        left = float(left)
        if allowed:
            self.send_response(200); body = b'{"seats_left": 120}\n'
        else:
            self.send_response(429); body = b'{"error": "too many requests"}\n'
            self.send_header("Retry-After", str(math.ceil((1 - left) / RATE)))   # seconds until 1 token
        self.send_header("X-RateLimit-Limit", str(CAP))
        self.send_header("X-RateLimit-Remaining", str(int(left)))
        self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass

print("ticket API on http://127.0.0.1:8090/seats (Ctrl+C to stop)", flush=True)
ThreadingHTTPServer(("127.0.0.1", 8090), API).serve_forever()
