"""OUR DEMO: a tiny HTTP server with a scaled-down 'GC pause'.
Every PERIOD seconds a background thread holds a global lock for PAUSE seconds
(stop-the-world), like Discord's Go service that slowed every ~2 minutes.
Normal work per request: about 2 ms. Python 3.13 stdlib only.
Usage: python3 pause_server.py PORT PERIOD PAUSE"""
import sys, threading, time
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
PORT=int(sys.argv[1]); PERIOD=float(sys.argv[2]); PAUSE=float(sys.argv[3])
world=threading.Lock()
def gc():
    while True:
        time.sleep(PERIOD-PAUSE)
        with world: time.sleep(PAUSE)
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        with world: pass          # waits if a 'GC' is running
        time.sleep(0.002)         # normal work
        b=b'ok'; self.send_response(200); self.send_header('Content-Length','2'); self.end_headers(); self.wfile.write(b)
    def log_message(self,*a): pass
threading.Thread(target=gc,daemon=True).start()
ThreadingHTTPServer.daemon_threads=True
ThreadingHTTPServer(('127.0.0.1',PORT),H).serve_forever()
