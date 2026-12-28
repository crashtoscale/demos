# Crash to Scale Deep Dive 2, OUR DEMO 1: retries at every layer multiply.
# Three real HTTP services on localhost: app -> api -> db. The db is down (always 503).
# Each caller makes up to ATTEMPTS tries. We count how many requests reach the db for ONE user tap.
# Python 3 standard library only. Run: python3 layers.py
import threading, urllib.request, urllib.error
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

hits = {"app": 0, "api": 0, "db": 0}
lock = threading.Lock()

def call(url, attempts):
    for _ in range(attempts):
        try:
            with urllib.request.urlopen(url, timeout=2) as r:
                return r.status
        except urllib.error.HTTPError:
            pass                      # 503: try again (no wait, to keep the demo short)
    return 503

def make(name, downstream, attempts):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_GET(self):
            with lock: hits[name] += 1
            status = 503 if downstream is None else call(downstream, attempts)
            self.send_response(503 if status != 200 else 200); self.end_headers()
    return H

def run(retry_layers):
    for k in hits: hits[k] = 0
    ports = {"db": 18003, "api": 18002, "app": 18001}
    servers = [
        ThreadingHTTPServer(("127.0.0.1", ports["db"]), make("db", None, 1)),
        ThreadingHTTPServer(("127.0.0.1", ports["api"]), make("api", f"http://127.0.0.1:{ports['db']}/", 3 if "api" in retry_layers else 1)),
        ThreadingHTTPServer(("127.0.0.1", ports["app"]), make("app", f"http://127.0.0.1:{ports['api']}/", 3 if "app" in retry_layers else 1)),
    ]
    for s in servers: threading.Thread(target=s.serve_forever, daemon=True).start()
    status = call(f"http://127.0.0.1:{ports['app']}/", 3 if "phone" in retry_layers else 1)
    for s in servers: s.shutdown(); s.server_close()
    return status, dict(hits)

for label, layers in (("every layer retries (3 attempts each)", ("phone", "app", "api")),
                      ("only the phone retries (3 attempts)", ("phone",))):
    status, h = run(layers)
    print(f"{label:40s} final={status}  app hits={h['app']}  api hits={h['api']}  db hits={h['db']}")
