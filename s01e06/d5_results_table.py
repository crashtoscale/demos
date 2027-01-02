"""OUR DEMO 5: the 'one table per report' idea (like Zerodha's DungBeetle, our own SQL).
A heavy P&L report runs once on the big table and its small result goes into its own table; the app then sorts/filters that table."""
import time
from common import psql, timed
REPORT = """SELECT symbol, count(*) AS trades, sum(CASE WHEN side='S' THEN qty*price ELSE -qty*price END) AS pnl
FROM trades WHERE user_id = {u} AND trade_date BETWEEN '2023-04-01' AND '2025-03-31' GROUP BY symbol"""
off = "SET max_parallel_workers_per_gather=0;"
psql("DROP INDEX IF EXISTS t_user_date;")
t, j = timed(REPORT.format(u=4242), off, runs=3)
print(f"report on the 20,000,000-row table, no index: {t:.0f} ms")
psql("DROP TABLE IF EXISTS job_pnl_user4242; CREATE TABLE job_pnl_user4242 AS " + REPORT.format(u=4242))
print("result table rows:", psql("SELECT count(*) FROM job_pnl_user4242"))
for q in ["SELECT * FROM job_pnl_user4242 ORDER BY pnl DESC", "SELECT * FROM job_pnl_user4242 WHERE pnl < 0 ORDER BY symbol"]:
    t, j = timed(q, runs=5); print(f"app query on result table ({q.split('FROM job_pnl_user4242 ')[1]}): {t:.3f} ms")
psql("CREATE INDEX t_user_date ON trades (user_id, trade_date); ANALYZE trades;")
# catalog cost of many tables
before = psql("SELECT pg_total_relation_size('pg_attribute')+pg_total_relation_size('pg_class')")
t0 = time.perf_counter()
psql("DO $$ BEGIN FOR i IN 1..20000 LOOP EXECUTE format('CREATE TABLE IF NOT EXISTS job_%s (symbol text, trades bigint, pnl numeric)', i); COMMIT; END LOOP; END $$;")
dt = time.perf_counter() - t0
after = psql("SELECT pg_total_relation_size('pg_attribute')+pg_total_relation_size('pg_class')")
print(f"create 20,000 result tables: {dt:.1f} s | pg_class+pg_attribute grew {(int(after)-int(before))/1e6:.1f} MB")
psql("DO $$ BEGIN FOR i IN 1..20000 LOOP EXECUTE format('DROP TABLE IF EXISTS job_%s', i); COMMIT; END LOOP; END $$;")
psql("DROP TABLE job_pnl_user4242;")
