# Episode 4 and Lab: Guardian MongoDB to PostgreSQL 2018

**What it shows:** JSON documents in PostgreSQL (`jsonb`), what a GIN index does and does not speed up, and the traps of copying live data from an old store to a new one: a copy race, timestamp ties, deletes and rollback. OUR EXAMPLE data: 24 lakh (2.4 million) synthetic articles, not Guardian data or code.

**Needs:** PostgreSQL 16 (start it with the Docker command in the [main README](../README.md#postgresql-and-redis-with-docker)), the `psql` client, Python 3 for `04_shadow_diff.py`. About 1 GB of free disk.

## Run

Tell `psql` where the database is, then run the files in order:

```bash
cd s01e04-guardian-mongodb-postgres-2018
export PGHOST=localhost PGUSER=postgres PGPASSWORD=postgres

psql -f 01_setup.sql          # 24 lakh rows, about 30 s
psql -f 02_query_index.sql    # EXPLAIN ANALYZE before and after a GIN jsonb_path_ops index
psql -f 02b_selective.sql     # a selective vs a broad JSONB query
psql -f 02c_ops_trap.sql      # the operator trap: ? does not use a jsonb_path_ops index
psql -f 03_copy_race.sql      # copy race, then the fix with INSERT ... ON CONFLICT DO UPDATE
python3 04_shadow_diff.py     # shadow traffic diff: real mismatch vs noise
psql -f 05_version_tie.sql    # timestamp tie vs version-number upsert
psql -f 06_delete_gap.sql     # deletes during a copy, fixed with tombstones
psql -f 07_rollback_gap.sql   # rollback and the reverse copy
```

No `psql` installed? Each SQL file also runs inside the Docker container: `docker exec -i cts-pg psql -U postgres < 01_setup.sql`

## Expected output

Each file has a matching `*_output.txt` with our run, and `DEMO_RESULTS.md` sums it up. What to look for:

- `01_setup.sql`: `2400000 | 581 MB`.
- `02_query_index.sql`: the tag query goes from a Parallel Seq Scan to a Bitmap Index Scan after the GIN index; the `? 'tag7'` version still scans the whole table.
- `03_copy_race.sql`: `same = f` after the mid-copy edit. The `ERROR: duplicate key value violates unique constraint` line is expected: it shows why a plain re-copy fails. After the upsert, `same = t`.
- `05` to `07`: each prints the wrong result first, then the fixed one.

Timings depend on your machine. Every file can be run again.

## Clean up

```bash
psql -c "DROP TABLE IF EXISTS content, authors, old_store, new_store"
```
