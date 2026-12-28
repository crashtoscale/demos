# OUR EXAMPLE: one request, two answers (old API vs new API), and how a diff separates real bugs from noise
import json
old = json.loads('{"id": 101, "headline": "Budget 2018: final", "tags": ["politics","budget"], "lastModified": "2018-03-01T10:01:00Z", "byline": "A. Writer"}')
new = json.loads('{"byline": "A. Writer", "id": 101, "headline": "Budget 2018: final", "tags": ["politics"], "lastModified": "2018-03-01T10:01:00.000Z"}')
def norm(d):
    d = dict(d); d["lastModified"] = d["lastModified"].replace(".000Z", "Z"); return d
print("GET /content/101")
print("key order different but same keys:", sorted(old) == sorted(new))
raw = {k for k in old if old[k] != new.get(k)}
print("raw differences:", sorted(raw))
real = {k for k in old if norm(old)[k] != norm(new).get(k)}
print("after normalising timestamps:", sorted(real))
for k in sorted(real): print(f"  REAL MISMATCH {k}: old={old[k]} new={new[k]}")
