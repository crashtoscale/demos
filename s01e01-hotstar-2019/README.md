# Episode 1: Hotstar 2019, retries at scale

OUR DEMO: 20,000 phones fail at the same moment and the server serves 2,000 requests a second. Compares a fixed 1 s retry with exponential backoff + full jitter.

- `retry_storm_demo.py`: the full demo. Output: `retry_storm_output.txt`
- `retry_demo_compact.py`: the short version shown on screen

Run: `python3 retry_storm_demo.py` (Python 3, standard library only)
