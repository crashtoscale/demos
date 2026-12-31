# OUR DEMOS (run 28 Dec 2026 in our cloud container: Go 1.27.5, Rust 1.100.1, 4 CPUs, GOMAXPROCS=4)
All numbers are our runs, not Discord's.

## Demo 1 scan.go: does GC cost depend on pointers? (5,000,000 Read-State-like entries, runtime.GC() timed 5x)
- map[int64]*RS with *int32 field (pointers): heap 277 MB, full GC cycle ~74-78 ms wall.
  gctrace: "0.028+66+0.006 ms clock ... 277->277->277 MB, 556 MB goal, 4 P (forced)"  => STW 0.028 ms + concurrent mark 66 ms + STW 0.006 ms
- map[int64]RS, value with a pointer field: 339 MB, ~50 ms.
- map[int64]RS, no pointers at all: heap 320 MB, full cycle ~1.4-1.5 ms. gctrace: "0.022+0.25+0.002 ms clock ... 320->320->320 MB, 641 MB goal"
- empty program: ~0.2 ms.
- STW pauses tiny in every case (single pauses ~20-60 us; total pause 1.0-1.7 ms over 15 cycles).

## Demo 2 lat2.go: request latency while a GC cycle runs (30 s, 20,000 req/s, spinning producer = 1 core, 3 workers, GC started at t=5,15,25 s)
latency = done - arrival time (queue wait + service). Floor ~73 us = channel hand-off in this VM.
- pointer cache (277-420 MB heap), 3 runs: GC cycle 98-172 ms. During GC: p99 19.8 / 22.0 / 22.6 ms, max 23.0 / 24.5 / 24.2 ms. Outside GC: p99 0.11 ms.
  10 ms windows with max > 1 ms: 34 / 23 / 28 (of 3,000). Stalls come in ~10-20 ms blocks across the mark phase.
  runtime/metrics (one run): mark assist 0.000 s, dedicated 0.58 s, idle 0.99 s, pause 0.005 s; total STW 1.85 ms over 11 cycles => latency NOT from STW, from mark-phase CPU/scheduling.
- flat cache, 2 runs: GC cycle 4-10 ms. During GC p99 0.21 / 0.78 ms, max 0.27 / 1.03 ms.
- Go source facts: runtime/proc.go forcegcperiod = 2*60*1e9 (2 min); forcePreemptNS = 10 ms; mgcpacer.go gcBackgroundUtilization = 0.25.

## Demo 3 lat3.go: how often does GC run? small live heap (100,000 entries), 8 KB garbage per request = ~160 MB/s, 30 s, no forced GC
- GOGC=100: 113 cycles (3.8/s), GC CPU 0.756 s (assist 0.060), pause total 25.7 ms, heap ~105 MB
- GOGC=400: 29 cycles (1.0/s), GC CPU 0.202 s, pause 6.2 ms, heap ~156 MB
- GOGC=off GOMEMLIMIT=1GiB: 6 cycles (0.2/s), GC CPU 0.067 s, pause 1.1 ms, heap ~333 MB
- 1 GiB ballast (Twitch 2019 trick), GOGC=100: 6 cycles, GC CPU 0.035 s
- p99 ~0.12 ms in all (load too light to show latency gain; Twitch's 45% p99 gain is their source number).

## Demo 4 rs/ (Rust, no GC): same load, 5M HashMap<i64, ReadState{.., Box<i32>}>, 3 runs
- p99 51.5 / 44.7 / 36.8 us; max 2.6 / 0.31 / 0.60 ms; 10 ms windows with max > 1 ms: 7 / 0 / 0. No periodic spikes.
- drop(entire 5M map) = 397 ms in one go (freeing is not free; per-eviction frees spread it out).
- Floors differ (Rust std mpsc ~20 us vs Go channel ~73 us here): compare spikes, not averages.
- Full gctrace line used on screen (run 28 Dec): gc 14 @1.413s 9%: 0.028+66+0.006 ms clock, 0.11+0/66/200+0.024 ms cpu, 277->277->277 MB, 556 MB goal, 0 MB stacks, 0 MB globals, 4 P (forced)

## Screen recording run (31 Dec, shown in the video): another cloud machine, slower, 4 cores, Go 1.27.5
- `SUMMARY=1 go run scan.go ptr`: layout A heap 277 MB, one GC cycle 318.0 ms (avg of 5)
- `SUMMARY=1 go run scan.go flat`: layout B heap 320 MB, one GC cycle 2.4 ms (avg of 5)
- Same code as the 28 Dec run (74 ms vs 1.4 ms); this machine is slower, the gap is bigger (~130x vs ~50x). Recorded in real time (Xvfb + xterm + tmux, ffmpeg x11grab).
