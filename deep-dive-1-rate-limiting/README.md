# Deep Dive 1: Rate Limiting

OUR DEMO: every number marked OUR DEMO in the video comes from these files.

- `fixed_window.py`: fixed window, 10 per 10 s, and the edge burst (20 in 0.8 s)
- `sliding_window.py`: sliding window log and counter on the same input
- `token_bucket.py`: token bucket, capacity 10, +2 per second
- `race.py`: 50 requests at once: GET then SET vs INCR (needs Redis)
- `token_bucket.lua`, `api_server.py`, `try_api.sh`: a ticket API with a Redis Lua token bucket, 429 + Retry-After (needs Redis on port 6390 and redis-py)
- `nginx_leaky.conf`, `try_nginx.sh`: nginx limit_req leaky bucket (needs nginx; the config writes to /tmp/ngx)
- `*_output.txt`: our output, `versions.txt`: what we ran it on

Run: `python3 fixed_window.py`
