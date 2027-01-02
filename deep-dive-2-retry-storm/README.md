# Deep Dive 2: Retry Storm

**What it shows:** the five demos in the video. Retries at every layer multiply (3 x 3 x 3 = 27 database hits for one tap), 20,000 phones retrying at once, a retry storm that keeps a fixed server down and the 10% retry budget that brings it back, and a circuit breaker in front of a hung server. OUR DEMO: our numbers, not any company's.

**Needs:** Python 3.8 or newer. Standard library only. Uses local ports 18001 to 18003 (`layers.py`), 18010 (`breaker.py`) and 8080 (`live/`).

## Run

```bash
cd deep-dive-2-retry-storm
python3 layers.py        # demo 1: real HTTP servers on localhost, a few seconds
python3 herd.py          # demo 2: fixed retry vs backoff vs backoff + full jitter
python3 storm.py         # demos 3 and 4: retry budget 10%
python3 breaker.py       # demo 5: 30 calls, 0.5 s timeout (about 20 s)
```

Try tonight (from the video):

```bash
python3 storm.py 0.5     # retry budget 50%: does the system come back?
```

The screen recording (real server, load client and live dashboard) is in [`live/`](live), with its own README.

## Expected output

Our runs are in the `*_output.txt` files. The simulations use a fixed seed, so `herd.py` and `storm.py` print exactly those lines. What to look for:

- `layers.py`: `db hits=27` when every layer retries, `db hits=3` when only the phone retries.
- `storm.py`: with no budget the system is `back to normal at: never`; with the 10% budget at `t=55 s`, and at `t=20 s` when the server also skips expired requests. With `0.5` it never comes back.
- `breaker.py`: 30 calls reach the dead service without a breaker, 6 with one.

Everything stops by itself. Nothing to clean up.
