# Deep Dive 1: Rate Limiting

**What it shows:** a fixed window and its edge burst (20 requests in 0.8 s), a sliding window on the same input, a token bucket, why the counter must be atomic (GET then SET vs INCR), a small ticket API that answers 429 + `Retry-After`, and nginx's `limit_req` (leaky bucket). OUR DEMO: every number marked OUR DEMO in the video comes from these files.

**Needs:** Python 3.8+, Redis 7 (start it with the Docker command in the [main README](../README.md#postgresql-and-redis-with-docker); the scripts use `localhost:6379`, change with `REDIS_HOST`/`REDIS_PORT`), the redis Python package, curl. nginx 1.18+ for the last demo only.

## Run

```bash
cd deep-dive-1-rate-limiting
python3 -m venv .venv && . .venv/bin/activate     # on Ubuntu, first: sudo apt install python3-venv
pip install -r requirements.txt

python3 fixed_window.py      # 12 requests in a row, then the edge burst (waits up to 10 s for the window edge)
python3 sliding_window.py    # the same edge test with a sliding window (about 20 s)
python3 token_bucket.py      # bucket of 10, +2 per second (about 10 s)
python3 race.py              # 50 requests at once: GET then SET vs INCR
```

The ticket API needs two terminals:

```bash
python3 api_server.py        # terminal 1 (activate .venv here too): API on http://127.0.0.1:8090/seats, Ctrl+C to stop
sh try_api.sh                # terminal 2
```

nginx leaky bucket (no root needed; nginx runs from `/tmp/ngx`):

```bash
sh start_nginx.sh            # starts nginx on 127.0.0.1:8091
sh try_nginx.sh
sh start_nginx.sh stop
```

## Expected output

Our runs are in the `*_output.txt` files (`versions.txt` says what we ran them on). What to look for:

- `fixed_window.py`: requests 11 and 12 get 429; then `20 requests allowed in 0.8 seconds, though the limit is 10 per 10 s`.
- `sliding_window.py`: 10 allowed just before the edge, 0 just after, 5 of 10 five seconds later.
- `token_bucket.py`: `allowed 10, rejected 10`, then `allowed 6, rejected 4`, then `allowed 11 of 15`.
- `race.py`: GET then SET lets far more than 10 through (ours: 48 to 50 of 50); INCR allows exactly 10 every time.
- `try_api.sh`: requests 1 to 5 get 200, 6 and 7 get 429 with `Retry-After: 1`, and 200 again after 2 s.
- `try_nginx.sh`: `/strict/` lets 1 of 8 through, `/queue/` lets 5 through spaced 0.5 s apart, `/burst/` lets 5 through at once.

## Clean up

The scripts only touch their own Redis keys (`rl:*`, `sw:*`, `tb:*`). All expire on their own except `rl:race`: remove it with `redis-cli DEL rl:race`. Stop the API with Ctrl+C and nginx with `sh start_nginx.sh stop`.
