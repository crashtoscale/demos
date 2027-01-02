"""OUR DEMO helpers: run SQL on PostgreSQL 16 with the psql client.
Connection defaults match the Docker command in README.md; override with PGHOST/PGPORT/PGUSER/PGPASSWORD/PGDATABASE."""
import json, os, re, statistics, subprocess
for k, v in {"PGHOST": "localhost", "PGPORT": "5432", "PGUSER": "postgres", "PGPASSWORD": "postgres", "PGDATABASE": "postgres"}.items():
    os.environ.setdefault(k, v)

def psql(sql, quiet=True):
    r = subprocess.run(["psql", "-X", "-q", "-A", "-t", "-v", "ON_ERROR_STOP=1", "-c", sql],
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr)
    return r.stdout.strip()

def explain(sql, setup=""):
    out = psql(setup + "EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + sql)
    j = json.loads(out)[0]
    return j

def plan_nodes(p):
    yield p
    for c in p.get("Plans", []):
        yield from plan_nodes(c)

def timed(sql, setup="", runs=5):
    """Median execution time (ms) of `runs` EXPLAIN ANALYZE runs after one warm-up, plus the last plan."""
    explain(sql, setup)
    ts, j = [], None
    for _ in range(runs):
        j = explain(sql, setup)
        ts.append(j["Execution Time"])
    return statistics.median(ts), j

def summary(j):
    nodes = list(plan_nodes(j["Plan"]))
    kinds = [n["Node Type"] + (" on " + n["Relation Name"] if "Relation Name" in n else "") +
             (" using " + n["Index Name"] if "Index Name" in n else "") for n in nodes]
    scanned = sum(n.get("Actual Rows", 0) * n.get("Actual Loops", 1) + n.get("Rows Removed by Filter", 0) * n.get("Actual Loops", 1)
                  for n in nodes if "Scan" in n["Node Type"] and "Relation Name" in n)
    pages = j["Plan"].get("Shared Hit Blocks", 0) + j["Plan"].get("Shared Read Blocks", 0)
    return kinds, scanned, pages
