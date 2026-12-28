# Episode 3: BookMyShow Coldplay 2024, many buyers, one seat

OUR EXAMPLE, not BookMyShow's code.

- `01_setup.sql`: seats and bookings tables (PostgreSQL 16)
- `race_naive.sh`: two buyers check-then-book at once, both get the seat
- `race_atomic.sh`: one conditional UPDATE each, only one wins
- `stress.sh`: 50 buyers at once, both ways
- `hold_expiry.sh`: a seat hold runs out, the next buyer gets it
- `bucket_sim.py`, `bucket_server.py`, `bucket_test.sh`: token bucket (8 tokens, 2 per second) with HTTP 429 + Retry-After
- `waitroom_redis.sh`: a waiting room as a Redis sorted set
- `try_it_tonight.sh`: the try-tonight task from the video
- `out_*.txt`: our output

The shell scripts expect PostgreSQL on socket dir /tmp/pg3 port 5498 (user demo) and Redis on port 6399. Change the PSQL and R lines at the top for your own setup. `try_it_tonight.sh` uses your normal PGHOST/PGUSER/PGDATABASE.
