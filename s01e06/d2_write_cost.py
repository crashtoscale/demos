"""OUR DEMO 2: nightly bulk insert of 2,000,000 rows into a table that already holds 20,000,000, with 0 / 1 / 3 / 6 indexes."""
import time
from common import psql
IDX = ["(user_id, trade_date)", "(symbol)", "(trade_date)", "(exchange)", "(price)", "(qty)"]
psql("DROP TABLE IF EXISTS batch; CREATE UNLOGGED TABLE batch AS SELECT * FROM trades ORDER BY random() LIMIT 2000000;")
for n in [0, 1, 3, 6]:
    psql("DROP TABLE IF EXISTS t2; CREATE TABLE t2 AS SELECT * FROM trades;")
    for i, cols in enumerate(IDX[:n]):
        psql(f"CREATE INDEX t2_i{i} ON t2 {cols};")
    psql("CHECKPOINT;")
    best = None
    for run in range(2):
        t0 = time.perf_counter()
        psql("BEGIN; INSERT INTO t2 SELECT * FROM batch; ROLLBACK;" if run == 0 else "INSERT INTO t2 SELECT * FROM batch;")
        dt = time.perf_counter() - t0
        best = dt
    size = psql("SELECT pg_size_pretty(pg_indexes_size('t2')) || ' indexes, ' || pg_size_pretty(pg_relation_size('t2')) || ' table' ")
    print(f"{n} indexes: insert 2,000,000 rows = {best:.1f} s | {size}")
psql("DROP TABLE t2; DROP TABLE batch;")
