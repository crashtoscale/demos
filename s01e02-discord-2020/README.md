# Episode 2: Discord 2020, garbage collector cost

**What it shows:** a Go program keeps millions of small read-state entries (each with a pointer) in a map and serves a tiny request every 0.2 ms. It prints latency once a second, and with `GODEBUG=gctrace=1` Go prints a line for every garbage collection, so you can see the collector's cost grow with the heap. OUR DEMO, not Discord's code.

**Needs:** Go 1.23 or newer. No other packages.

## Run

```bash
cd s01e02-discord-2020
GODEBUG=gctrace=1 go run gc_forced_demo.go 5000000
```

The argument is the number of entries (default 5,000,000, about 300 MB of memory). Use `1000000` on a small machine.

The program runs for 5.5 minutes. Go forces a garbage collection at least every 2 minutes even when nothing else triggers one, so watch the `gc ... (forced)` lines and the latency lines around t=120 s and t=240 s. Stop early with Ctrl+C.

## Expected output

One latency line per second on stdout, and `gc N @...` lines from the runtime on stderr. Our runs are in `gctrace_1M.txt`, `gctrace_5M.txt` and `latency_5M.txt`, for example:

```
t=  0s n=864 avg=2.255µs p50=2.154µs p99=3.497µs max=20.886µs
```

Your numbers will differ with your machine. For a side-by-side with and without pointers, and the same load in Rust, see [Deep Dive 5](../s01dd5-gc-pauses).
