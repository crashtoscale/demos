"""OUR DEMO 4: monthly partitions. Same 20,000,000 rows split by month; a one-month query touches 1 partition of 24."""
from common import psql, timed, summary
psql("""DROP TABLE IF EXISTS trades_p;
CREATE TABLE trades_p (LIKE trades) PARTITION BY RANGE (trade_date);
DO $$ DECLARE d date := '2023-04-01'; BEGIN
  WHILE d < '2025-04-01' LOOP
    EXECUTE format('CREATE TABLE trades_p_%s PARTITION OF trades_p FOR VALUES FROM (%L) TO (%L)', to_char(d,'YYYYMM'), d, (d + interval '1 month')::date);
    d := (d + interval '1 month')::date; END LOOP; END $$;
INSERT INTO trades_p SELECT * FROM trades; ANALYZE trades_p;""")
print("partitions:", psql("SELECT count(*) FROM pg_inherits WHERE inhparent='trades_p'::regclass"))
Q = "SELECT count(*), sum(qty) FROM {} WHERE trade_date BETWEEN '2024-06-01' AND '2024-06-30'"
off = "SET max_parallel_workers_per_gather=0;"
for t_ in ["trades", "trades_p"]:
    t, j = timed(Q.format(t_), off, runs=3)
    k = summary(j)[0]
    print(f"{t_}: {t:.0f} ms | scans {[x for x in k if 'Scan' in x]}")
