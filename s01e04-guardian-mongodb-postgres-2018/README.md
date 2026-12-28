# Episode 4 and Lab: Guardian MongoDB to PostgreSQL 2018

OUR EXAMPLE data: 24 lakh synthetic articles, not Guardian data. PostgreSQL 16.

Run the files in order with psql. `DEMO_RESULTS.md` sums up what we measured.

- `01_setup.sql`: authors + content (jsonb) tables, 24 lakh rows
- `02_query_index.sql`: EXPLAIN ANALYZE before and after a GIN jsonb_path_ops index
- `02b_selective.sql`: a selective vs a broad JSONB query
- `02c_ops_trap.sql`: the operator trap (`?` does not use a jsonb_path_ops index)
- `03_copy_race.sql`: a copy race, then the fix with INSERT ... ON CONFLICT DO UPDATE
- `04_shadow_diff.py`: shadow traffic diff, real mismatch vs noise (Python 3)
- `05_version_tie.sql`: timestamp tie vs version-number upsert
- `06_delete_gap.sql`: deletes during a copy, fixed with tombstones
- `07_rollback_gap.sql`: rollback and the reverse copy
- `*_output.txt`: our output

Example: `psql -f 01_setup.sql && psql -f 02_query_index.sql`
