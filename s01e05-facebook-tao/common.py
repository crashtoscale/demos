import sqlite3, threading, time
class DB:
    """A real SQLite table standing in for MySQL. Counts every query that reaches it."""
    def __init__(self, delay=0.005):
        self.c = sqlite3.connect(":memory:", check_same_thread=False)
        self.c.execute("CREATE TABLE kv(k TEXT PRIMARY KEY, v TEXT)")
        self.lock = threading.Lock(); self.queries = 0; self.delay = delay
    def read(self, k):
        with self.lock:
            self.queries += 1
        time.sleep(self.delay)              # a DB read costs time (5 ms here)
        with self.lock:
            r = self.c.execute("SELECT v FROM kv WHERE k=?", (k,)).fetchone()
        return r[0] if r else None
    def write(self, k, v):
        with self.lock:
            self.queries += 1
            self.c.execute("INSERT INTO kv VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v", (k, v)); self.c.commit()
