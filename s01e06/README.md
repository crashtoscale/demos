# S01E06 · Zerodha's Postgres: indexes, partitions, one table per report

**What it shows:** on a 20 million row trades table: a composite index vs a full scan and why column order matters, what each extra index costs on writes, when a seq scan beats an index, monthly partitions and partition pruning, and one result table per report. OUR DEMOS with synthetic data (20 million fake trades), not Zerodha's schema or data. Not affiliated with Zerodha.

**Needs:** PostgreSQL 16 (start it with the Docker command in the [main README](../README.md#postgresql-and-redis-with-docker)), the `psql` client, Python 3.8+ (standard library only). About 6 GB of free disk while `d2_write_cost.py` runs. The scripts connect to `localhost:5432` as `postgres`/`postgres`; set `PGHOST`, `PGUSER`, `PGPASSWORD` etc. to use your own.

## Run

Run from inside the folder, so the scripts can find `common.py`:

```bash
cd s01e06
export PGHOST=localhost PGUSER=postgres PGPASSWORD=postgres   # for psql; the Python scripts use these defaults anyway

psql -f setup.sql              # builds the 20 million row trades table (about 1 minute, 1.3 GB)
python3 d1_index.py            # seq scan vs composite index vs reversed column order (about 1 minute)
python3 d2_write_cost.py       # 2 million inserts with 0, 1, 3, 6 indexes (slow: about 8 minutes)
python3 d3_seq_beats_index.py  # price > 460 (85% of rows): seq scan beats a forced index (3 to 5 minutes)
python3 d4_partitions.py       # one big table vs 24 monthly partitions (partition pruning)
python3 d5_results_table.py    # one result table per report, and what 20,000 tables cost the catalog
```

`q1.sql`, `q3.sql`, `q4.sql` and `q5.sql` are the queries typed on screen, for example `psql -f q1.sql`. `q4.sql` needs the `trades_p` table that `d4_partitions.py` builds.

## Expected output

The `.out` files hold our recorded runs, and `plans.txt` the query plans. Your timings will differ with hardware; rows and pages touched should be close:

- `d1`: 110 rows; the `(user_id, trade_date)` index touches 113 pages in well under 1 ms; `(trade_date, user_id)` touches about 26,600 pages.
- `d2`: insert time grows with every index (ours: 1.2 s with none, 43.5 s with 6).
- `d3`: 85% of rows match; the planner's seq scan is about 10x faster than the forced index scan.
- `d4`: 24 partitions; the June query scans only `trades_p_202406`.
- `d5`: the report table answers in a fraction of a millisecond; 20,000 tables grow the catalog by tens of MB (ours: about 100 MB on a fresh database, less on a rerun).

## Clean up

```bash
psql -c "DROP TABLE IF EXISTS trades, trades_p, get_profit_user4242 CASCADE"
```
