"""OUR DEMO 3 (v2): when a seq scan beats an index. Index on price (no link to the table's physical order);
price > 460 matches 85% of rows. Planner's seq scan vs a forced index scan: time (median of 3) and pages touched."""
from common import psql, timed, summary
psql("DROP INDEX IF EXISTS t_exch; CREATE INDEX IF NOT EXISTS t_price ON trades (price); ANALYZE trades;")
Q = "SELECT sum(qty) FROM trades WHERE price > 460"
print("share of rows with price > 460:", psql("SELECT round(100.0*avg((price>460)::int),1) FROM trades"), "%")
off = "SET max_parallel_workers_per_gather=0;"
for lab, st in (("planner choice", off), ("forced index scan", off + "SET enable_seqscan=off; SET enable_bitmapscan=off;")):
    t, j = timed(Q, st, runs=3)
    b = j["Plan"].get("Shared Hit Blocks", 0) + j["Plan"].get("Shared Read Blocks", 0)
    print(f"{lab}: {t:.0f} ms | pages touched {b:,} | plan {summary(j)[0]}")
