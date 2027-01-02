# Deep Dive 3: Autoscaling

**What it shows:** a traffic spike from 5,000 to 25,000 requests a second, handled by a CPU rule checked every 60 s, a request-rate rule checked every 15 s, and scaling ahead of time. Then an innings break: scale-in at once vs a 300 s stabilization window. OUR SIMULATION: one server serves 1,000 requests a second and a new server takes 90 s to start serving. The numbers are ours.

**Needs:** Python 3.8 or newer. Standard library only.

## Run

The real run in the video, one policy at a time:

```bash
cd deep-dive-3-autoscaling
python3 autoscale_sim.py --policy A   # CPU rule, checked every 60 s
python3 autoscale_sim.py --policy B   # request rule, checked every 15 s
python3 autoscale_sim.py --policy C   # pre-scaled to 50 servers
```

All three with the full timeline, and the scale-in demo:

```bash
python3 autoscale_sim.py     # prints every step, writes sim_output.json
python3 scalein_sim.py       # writes scalein_output.json
```

## Expected output

The simulation has no randomness, so you get exactly these lines:

```
policy A (CPU, every 60 s): failed = 18,37,500 requests
policy B (req/s, every 15 s): failed = 6,67,500 requests
policy C (pre-scaled 50): failed = 0 requests
```

`scalein_sim.py` prints `fast 450000 20` (scale-in at once: 4.5 lakh failed requests, down to 20 servers) and `stab 0 50` (with the 300 s window: none failed, 50 servers kept). Each finishes in under a second. Running them rewrites the two JSON files with the same content.
