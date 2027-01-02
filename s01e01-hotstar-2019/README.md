# Episode 1: Hotstar 2019, retries at scale

**What it shows:** 20,000 phones fail at the same moment and the server can serve 2,000 requests a second. A fixed 1 s retry vs exponential backoff + full jitter. OUR DEMO, a simulation, not Hotstar's code or numbers.

**Needs:** Python 3.8 or newer. Standard library only.

## Run

```bash
cd s01e01-hotstar-2019
python3 retry_storm_demo.py      # the demo run on screen in the video
python3 retry_demo_short.py      # the short version from the video description, same output
```

## Expected output

The same every time (fixed random seed):

```
20,000 phones fail at once; server serves 2,000/s
fixed 1 s retry  peak 18,000/s  extra retries 90,000  done t=9 s
backoff + jitter peak 10,747/s  extra retries 40,360  done t=37 s
```

Change `CAPACITY` or `CLIENTS` at the top of the file to see what changes. It finishes by itself in under a second; nothing to clean up.
