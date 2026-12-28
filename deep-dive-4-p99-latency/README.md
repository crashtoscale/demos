# Deep Dive 4: p99 latency (Crash to Scale)

Code we ran for the video "p99 Latency Kya Hai? Average Kyun Jhooth Bolta Hai". Python 3.10+ standard library only.

## 1. A server that freezes
`pause_server.py PORT PERIOD PAUSE` answers every request in about 2 ms, but every PERIOD seconds it holds one global lock for PAUSE seconds (a small stand-in for a stop-the-world GC pause).

```
python3 pause_server.py 8099 10 0.3
```

## 2. Open-loop vs closed-loop load
`load.py URL open|closed SECONDS [RATE] [RAW_JSON_OUT]`
- `open`: fixed RATE requests per second; latency measured from the time each request *should* have been sent (like `wrk2 -R`).
- `closed`: one connection, next request only after the reply (like a simple loop, or `wrk` without `-R`).

```
python3 load.py http://127.0.0.1:8099/ open 60 100
python3 load.py http://127.0.0.1:8099/ closed 60
```

Our run (28 Dec 2026, `run3.jsonl`):

| test | requests | avg ms | p50 | p95 | p99 | max |
|---|---|---|---|---|---|---|
| open, 100/s | 6,000 | 8.17 | 3.63 | 3.96 | 205.95 | 303.64 |
| closed | 18,664 | 3.21 | 3.10 | 3.34 | 3.53 | 303.43 |

Same server, same freezes. The closed-loop tester waits with the server, so only 6 slow requests get recorded: coordinated omission.

## 3. Simulations
`python3 sims.py` (seed 7) writes `sims_output.json`:
- **merge**: averaging two servers' p99 (300 and 5.98 ms) gives 152.99 ms; the true p99 of all requests is 300 ms.
- **fanout**: a server that is slow 1% of the time; with 100 parallel calls, 63.35% of user requests take over 1 s (math: 1 − 0.99^100 = 63.4%).
- **hedge**: send a second copy after the p95 time and take the first reply: p99 1,000 → 12.0 ms for 4.85% extra requests.

The simulations assume servers are slow independently of each other.

Sources: Discord engineering blog (2020), Dean and Barroso "The Tail at Scale" (CACM 2013), wrk2 README (Gil Tene), Prometheus docs "Histograms and summaries".
