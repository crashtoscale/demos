# Episode 3: BookMyShow Coldplay 2024, many buyers, one seat

**What it shows:** two buyers (and then 50) race for seat A-101 in PostgreSQL. Check-then-book sells the seat twice; one conditional `UPDATE` lets exactly one win. Also a seat hold that runs out, a token bucket that answers HTTP 429 + `Retry-After`, and a waiting room as a Redis sorted set. OUR EXAMPLE, not BookMyShow's code.

**Needs:** bash, PostgreSQL 16 with the `psql` client, Redis with `redis-cli`, Python 3.8+, curl. Start PostgreSQL and Redis with the two Docker commands in the [main README](../README.md#postgresql-and-redis-with-docker). The scripts connect to `localhost:5432` as `postgres`/`postgres` and Redis on `localhost:6379`; set `PGHOST`, `PGUSER`, `PGPASSWORD`, `REDIS_PORT` etc. to use your own.

## Run

```bash
cd s01e03-bookmyshow-coldplay-2024
bash race_naive.sh       # both buyers get the seat
bash race_atomic.sh      # only one wins
bash hold_expiry.sh      # run right after race_atomic.sh: Rohan's hold runs out, Neha gets the seat
bash stress.sh           # 50 buyers at once, both ways
python3 bucket_sim.py    # token bucket second by second (no database needed)
bash bucket_test.sh      # real HTTP server on port 8088: 12 requests at once, then 3 more
bash waitroom_redis.sh   # waiting room in Redis
bash try_it_tonight.sh   # the try-tonight task from the video
```

## Expected output

The `out_*.txt` files hold our runs. What to look for:

- `race_naive.sh`: two rows in bookings for A-101 (rohan and neha).
- `race_atomic.sh`: one buyer gets `UPDATE 1`, the other `UPDATE 0`; the seat is HELD by one name.
- `stress.sh`: check-then-book gives many bookings (often all 50); the conditional UPDATE gives `1 x UPDATE 1, 49 x UPDATE 0`.
- `bucket_test.sh`: 8 of the first 12 requests get 200 and 4 get `429  Retry-After: 1` (which ones depends on arrival order), then 200 again a second later.
- `waitroom_redis.sh`: aman is at rank 2, then rank 0 after two people are let in.
- `try_it_tonight.sh`: part A prints a count above 1 (our runs: 19, 44, 50); part B prints `1 UPDATE 1` and `49 UPDATE 0`.

Which buyer wins a race changes from run to run. That is the point.

## Clean up

The scripts only use the tables `seats` and `bookings` and the Redis key `waitroom`. To remove them: `psql -h localhost -U postgres -c "DROP TABLE IF EXISTS bookings, seats"` (password `postgres`) and `redis-cli DEL waitroom`. `bucket_test.sh` stops its own server.
