# Crash to Scale: demo code

Runnable demos from the Crash to Scale videos (YouTube @CrashToScale). Each folder has its own README with the exact commands, and the output we got when we ran it.

Every number these demos print is **our own demo or example**, run on our machine. They are not the numbers of the companies named in the episodes, and none of this is their code. Timings depend on your machine: compare the shape of the result, not the exact milliseconds.

## Demos

| Folder | Video | What it shows | Needs |
|---|---|---|---|
| [s01e01-hotstar-2019](s01e01-hotstar-2019) | Episode 1: Hotstar 2019 | 20,000 phones retry at once: fixed retry vs backoff + jitter | Python 3 |
| [s01e02-discord-2020](s01e02-discord-2020) | Episode 2: Discord 2020 | Go garbage collector cost on a large in-memory cache | Go |
| [s01e03-bookmyshow-coldplay-2024](s01e03-bookmyshow-coldplay-2024) | Episode 3: BookMyShow Coldplay 2024 | Seat races in PostgreSQL, token bucket, Redis waiting room | PostgreSQL, Redis, Python 3 |
| [s01e04-guardian-mongodb-postgres-2018](s01e04-guardian-mongodb-postgres-2018) | Episode 4 and its Lab: Guardian 2018 | JSONB, GIN indexes, EXPLAIN ANALYZE, safe copy, upserts, tombstones | PostgreSQL |
| [s01e05-facebook-tao](s01e05-facebook-tao) | Episode 5: Facebook TAO | Look-aside cache, stale sets, leases, thundering herd, tiers | Python 3 |
| [s01e06](s01e06) | Episode 6: Zerodha's Postgres | Composite indexes, index write cost, seq scan vs index, partitions | PostgreSQL, Python 3 |
| [deep-dive-1-rate-limiting](deep-dive-1-rate-limiting) | Deep Dive 1: Rate Limiting | Fixed and sliding windows, token bucket, nginx leaky bucket, race | Redis, Python 3, nginx (one demo) |
| [deep-dive-2-retry-storm](deep-dive-2-retry-storm) | Deep Dive 2: Retry Storm | Retry multiplication, herd, retry storm, retry budget, circuit breaker | Python 3 |
| [deep-dive-3-autoscaling](deep-dive-3-autoscaling) | Deep Dive 3: Autoscaling | Reactive vs scheduled scaling on a spike, scale-in too fast | Python 3 |
| [deep-dive-4-p99-latency](deep-dive-4-p99-latency) | Deep Dive 4: p99 Latency | Average vs p99, merging percentiles, fan-out, coordinated omission, hedging | Python 3 |
| [s01dd5-gc-pauses](s01dd5-gc-pauses) | Deep Dive 5: GC Pauses | Go GC with and without pointers, latency during GC, GOGC and GOMEMLIMIT, the same load in Rust | Go, Rust |

## Setup

```bash
git clone https://github.com/crashtoscale/demos.git
cd demos
```

Tested on Linux with Python 3.10 and 3.13, Go 1.23, current stable Rust, PostgreSQL 16, Redis 7 and nginx 1.24. The commands are for a Linux or macOS terminal (bash or zsh). On Windows, use WSL (Ubuntu).

Python demos use only the standard library, except Deep Dive 1, which needs `pip install redis`.

### PostgreSQL and Redis with Docker

The database demos expect PostgreSQL on `localhost:5432` (user `postgres`, password `postgres`) and Redis on `localhost:6379`. The easiest way to get both:

```bash
docker run -d --name cts-pg -p 5432:5432 -e POSTGRES_PASSWORD=postgres --shm-size=1g postgres:16
docker run -d --name cts-redis -p 6379:6379 redis:7
```

You also need the command-line clients `psql` and `redis-cli`:

- Ubuntu or WSL: `sudo apt install postgresql-client redis-tools`
- macOS: `brew install postgresql@16 redis`

Already running your own PostgreSQL or Redis? Set `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`, `PGDATABASE` and `REDIS_HOST`, `REDIS_PORT`, and the demos use them. The demos only create and drop their own tables and keys.

When you are done:

```bash
docker rm -f cts-pg cts-redis
```
