"""OUR DEMO 1: one user's trades for one financial year on 20,000,000 rows. No index vs composite index (user_id, trade_date)."""
from common import psql, timed, summary
Q = "SELECT * FROM trades WHERE user_id = 4242 AND trade_date BETWEEN '2024-04-01' AND '2025-03-31' ORDER BY trade_date"
psql("DROP INDEX IF EXISTS t_user_date; DROP INDEX IF EXISTS t_date_user;")
print("rows in table:", psql("SELECT count(*) FROM trades"))
for label, setup in [("no index, parallel seq scan", ""), ("no index, 1 worker", "SET max_parallel_workers_per_gather=0;")]:
    t, j = timed(Q, setup)
    k, scanned, pages = summary(j)
    print(f"{label}: {t:.1f} ms | rows returned {j['Plan']['Actual Rows']} | plan {k}")
psql("CREATE INDEX t_user_date ON trades (user_id, trade_date); ANALYZE trades;")
print("index t_user_date size:", psql("SELECT pg_size_pretty(pg_relation_size('t_user_date'))"))
t, j = timed(Q)
k, scanned, pages = summary(j)
print(f"index (user_id, trade_date): {t:.3f} ms | rows returned {j['Plan']['Actual Rows']} | pages touched {pages} | plan {k}")
# column order: date first
psql("DROP INDEX t_user_date; CREATE INDEX t_date_user ON trades (trade_date, user_id); ANALYZE trades;")
t, j = timed(Q)
k, scanned, pages = summary(j)
print(f"index (trade_date, user_id): {t:.3f} ms | pages touched {pages} | plan {k}")
psql("DROP INDEX t_date_user; CREATE INDEX t_user_date ON trades (user_id, trade_date); ANALYZE trades;")
