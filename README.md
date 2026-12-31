# Crash to Scale: demo code

Runnable demos from the Crash to Scale videos (YouTube @CrashToScale). Each folder holds the code and the output we got when we ran it.

Every number these demos print is **our own demo or example**, run on our machine. They are not the numbers of the companies named in the episodes, and none of this is their code.

| Folder | Video | What it shows |
|---|---|---|
| [s01e01-hotstar-2019](s01e01-hotstar-2019) | Episode 1: Hotstar 2019 | 20,000 phones retry at once: fixed retry vs backoff + jitter |
| [s01e02-discord-2020](s01e02-discord-2020) | Episode 2: Discord 2020 | Go garbage collector pauses on a large in-memory cache |
| [s01e03-bookmyshow-coldplay-2024](s01e03-bookmyshow-coldplay-2024) | Episode 3: BookMyShow Coldplay 2024 | Seat races in PostgreSQL, token bucket, Redis waiting room |
| [s01e04-guardian-mongodb-postgres-2018](s01e04-guardian-mongodb-postgres-2018) | Episode 4 and its Lab: Guardian 2018 | JSONB, GIN indexes, EXPLAIN ANALYZE, safe copy, upserts, tombstones |
| [s01e05-facebook-tao](s01e05-facebook-tao) | Episode 5: Facebook TAO | Look-aside cache, stale sets, leases, thundering herd, tiers |
| [s01e06](s01e06) | Episode 6: Zerodha's Postgres | Composite indexes, write cost of indexes, seq scan vs index, partitions, one table per report |
| [s01dd5-gc-pauses](s01dd5-gc-pauses) | Deep Dive 5: GC Pauses | Go GC cost with and without pointers, latency during GC, GOGC and GOMEMLIMIT, the same load in Rust |
| [deep-dive-1-rate-limiting](deep-dive-1-rate-limiting) | Deep Dive 1: Rate Limiting | Fixed and sliding windows, token bucket, nginx leaky bucket, race |
| [deep-dive-2-retry-storm](deep-dive-2-retry-storm) | Deep Dive 2: Retry Storm | Retry multiplication, herd, retry storm, retry budget, circuit breaker |
| [deep-dive-3-autoscaling](deep-dive-3-autoscaling) | Deep Dive 3: Autoscaling | Reactive vs scheduled scaling on a spike, scale-in too fast |
| [deep-dive-4-p99-latency](deep-dive-4-p99-latency) | Deep Dive 4: p99 Latency | Average vs p99, merging percentiles, fan-out, coordinated omission, hedged requests |

Most demos need only Python 3 (standard library). Where a demo needs PostgreSQL, Redis, nginx, Go or Rust, its folder README says so.
