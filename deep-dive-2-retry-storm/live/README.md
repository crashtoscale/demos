# Live retry storm (the screen recording in the video)

OUR DEMO, run for real: a real HTTP server, a real load client and a live dashboard, all on localhost.
Python 3, standard library only. Scale is 1/10 of `storm.py`, same story.

- `server.py`: asyncio HTTP server on port 8080 that serves 100 requests a second. `GET /slow` makes its disk slow for 8 s (40 a second).
- `client.py`: 80 users a second. Each waits 1 s for an answer, then tries again, 3 tries at most.
- `dashboard.py`: live charts of requests arriving and users getting an answer, read from the server's `/stats`.
- `config.py`: both programs re-read it every second, so you can change it while they run.

Run each in its own terminal, from this folder:

```
python3 server.py
python3 client.py
python3 dashboard.py
curl localhost:8080/slow
```

After the slowdown ends the server is fine, but retries keep traffic at 240 a second and nobody gets an answer.
Now edit `config.py` while everything runs:

```
RETRY_BUDGET = 0.10     # client: retries may be at most 10% of traffic
DROP_EXPIRED = True     # server: skip requests whose client already gave up
```

Users get answers again within about 2 seconds. Try only one of the two changes and see what happens.
