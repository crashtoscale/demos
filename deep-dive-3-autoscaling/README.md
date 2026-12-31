# Deep Dive 3: Autoscaling

OUR SIMULATION: one server serves 1,000 requests a second; a new server takes 90 s to start serving. Numbers are ours.

- `autoscale_sim.py`: a spike from 5,000 to 25,000 requests a second. CPU rule vs request rule vs scheduled scaling. Output: `sim_output.json`
- `scalein_sim.py`: an innings break, scale-in at once vs a 300 s stabilization window. Output: `scalein_output.json`

Run: `python3 autoscale_sim.py` (Python 3, standard library only)

The real run in the video types one policy at a time and prints one line each:

    python3 autoscale_sim.py --policy A   # CPU rule, checked every 60 s
    python3 autoscale_sim.py --policy B   # request rule, checked every 15 s
    python3 autoscale_sim.py --policy C   # pre-scaled to 50 servers
