# Deep Dive 2: Retry Storm

OUR DEMO: the 5 demos in the video. Python 3, standard library only. Each `*_output.txt` is what we got.

- `layers.py`, demo 1: retries at every layer multiply, 3 x 3 x 3 = 27 database hits for one tap (real HTTP servers on localhost)
- `herd.py`, demo 2: 20,000 phones fail at once, the server serves 2,000 a second; fixed retry vs backoff vs backoff + full jitter
- `storm.py`, demos 3 and 4: a 10 s slowdown, then the server is fixed. With retries the system never comes back; a 10% retry budget brings it back
- [`live/`](live): the screen recording. A real HTTP server, load client and live dashboard; slow the disk, watch the storm stay, fix it by editing `config.py` while it runs
- `breaker.py`, demo 5: a circuit breaker in front of a hung server (30 calls, 0.5 s timeout)

Try tonight (from the video):

```
python3 storm.py        # retry budget 10%
python3 storm.py 0.5    # retry budget 50%: does the system come back?
```
