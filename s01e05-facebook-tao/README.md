# Episode 5: Facebook 2010 outage and TAO

**What it shows:** a look-aside cache in front of a database, the stale-set race and how a lease fixes it, a thundering herd on one hot key, a post with 5,000 likes stored as one cached list vs TAO-style association rows, and follower/leader cache tiers. OUR DEMO: Python + SQLite stand in for MySQL and memcache. Timings and query counts are ours, not Facebook's.

**Needs:** Python 3.8 or newer. Standard library only (SQLite is built in).

## Run

Run from inside the folder, so the scripts can find `common.py`:

```bash
cd s01e05-facebook-tao
python3 d1_cache_aside.py   # look-aside cache, delete on write
python3 d2_stale_set.py     # the stale set race, fixed with a lease token
python3 d3_herd.py          # thundering herd on one hot key, with and without a lease
python3 d4_edge_list.py     # 5,000 likes: one cached list vs association rows
python3 d5_tiers.py         # follower and leader tiers, write path and refill
```

Each finishes in a few seconds.

## Expected output

Our runs are in the `*.out` files. What to look for:

- `d1`: read 1 is a MISS (about 5 ms), reads 2 and 3 are HITs; after the write the next read is a MISS and returns 11. `DB queries total: 4`.
- `d2`: without a lease, reader C gets 10 from the cache while the database says 11. With a lease, A's late SET is rejected and C gets 11.
- `d3`: without a lease almost all 1,000 readers hit the database (ours: 942 to 1,000, it varies); with a lease, exactly 1.
- `d4` and `d5` print the same lines every time.

Nothing to clean up: the database lives in memory.
