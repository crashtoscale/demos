# Episode 5: Facebook 2010 outage and TAO

OUR DEMO: Python + SQLite standing in for MySQL and memcache. Timings and query counts are ours, not Facebook's.

- `common.py`: a SQLite table that counts every query reaching it
- `d1_cache_aside.py`: look-aside cache, delete on write
- `d2_stale_set.py`: the stale set race, fixed with a lease token
- `d3_herd.py`: thundering herd on one hot key, with and without a lease
- `d4_edge_list.py`: a post with 5,000 likes: one cached list vs TAO-style association rows
- `d5_tiers.py`: follower and leader tiers, the write path and refill messages
- `*.out`: our output

Run: `python3 d1_cache_aside.py` (Python 3, standard library only; keep common.py in the same folder)
