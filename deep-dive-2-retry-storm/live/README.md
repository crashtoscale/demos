# Live retry storm (the screen recording in Deep Dive 2)

**What it shows:** a retry storm, run for real: a real HTTP server, a real load client and a live dashboard, all on localhost. Slow the disk for 8 s, watch the storm keep the server down after the disk is fine again, then fix it by editing `config.py` while everything runs. OUR DEMO, 1/10 of the scale of `storm.py`, same story.

**Needs:** Python 3.8 or newer, standard library only. Port 8080 free. Three terminals, all in this folder.

- `server.py`: asyncio HTTP server on port 8080 that serves 100 requests a second. `GET /slow` makes its disk slow for 8 s (40 a second).
- `client.py`: 80 users a second. Each waits 1 s for an answer, then tries again, 3 tries at most.
- `dashboard.py`: live charts of requests arriving and users getting an answer, read from the server's `/stats`.
- `config.py`: both programs re-read it every second, so you can change it while they run.

## Run

```bash
cd deep-dive-2-retry-storm/live
python3 server.py        # terminal 1
python3 client.py        # terminal 2
python3 dashboard.py     # terminal 3 (make the window wide)
```

When the dashboard shows about 80 answers a second, slow the disk from any terminal:

```bash
curl localhost:8080/slow
```

(No curl? `python3 -c "import urllib.request as u; print(u.urlopen('http://localhost:8080/slow').read())"`)

## Expected output

After the 8 s slowdown the server is fine, but retries keep traffic at 240 a second and nobody gets an answer. The server prints lines like `in 240/s │ ok 0/s │ late 96/s │ queue 2,658`, with the queue growing.

Now edit `config.py` while everything runs:

```python
RETRY_BUDGET = 0.10     # client: retries may be at most 10% of traffic
DROP_EXPIRED = True     # server: skip requests whose client already gave up
```

Users get answers again within a few seconds (`in 80/s │ ok 80/s │ queue 0`). Try only one of the two changes and see what happens.

## Stop and reset

Press Ctrl+C in each terminal. Set `config.py` back to `RETRY_BUDGET = None` and `DROP_EXPIRED = False` for the next run. The client writes `client_stats.json`, which you can delete.
