# S01E06 · Zerodha's Postgres: indexes, partitions, one table per report

Our own demos for Crash to Scale episode 6. Synthetic data (20 million fake trades), not Zerodha's schema or data. Not affiliated with Zerodha.

Needs PostgreSQL 16 on a local socket (/tmp, user postgres) and Python 3.

```bash
psql -h /tmp -U postgres -f setup.sql          # builds the 20 million row trades table (takes a few minutes)
python3 d1_index.py            # seq scan vs composite index vs reversed column order
python3 d2_write_cost.py       # 2 million inserts with 0, 1, 3, 6 indexes (slow: about 8 minutes)
python3 d3_seq_beats_index.py  # price > 460 (85% of rows): seq scan beats a forced index
python3 d4_partitions.py       # one big table vs 24 monthly partitions (partition pruning)
python3 d5_results_table.py    # one result table per report, and what 20,000 tables cost the catalog
```

The `.out` files hold the output of our recorded runs. `q1.sql`, `q3.sql`, `q4.sql`, `q5.sql` are the queries typed on screen. Your timings will differ with hardware; the page counts should be close.
