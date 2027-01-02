# Deep Dive 5: Garbage collection pauses (Go vs Rust)

Code for the Crash to Scale deep dive on Go's garbage collector, which pairs with Episode 2 (Discord, 2020).
Every number in the video marked OUR DEMO comes from these programs. They were run on a 4-core cloud machine
(Go 1.27.5, Rust 1.100.1). Your numbers will differ with your machine; compare the shapes, not the exact values.

Discord's own numbers are in their post, "Why Discord is switching from Go to Rust" (2020). These demos are ours, not Discord's code.

**Needs:** Go 1.23 or newer, Rust stable with cargo, about 1 GB of free memory, 4 CPU cores or more for steady numbers. No other packages. Demos 2 and 3 run for 30 s each.

## Demo 1: does GC cost depend on pointers? (`go/scan.go`)
5,000,000 Read-State-like entries in two layouts: with pointers, and with no pointers inside.

    cd s01dd5-gc-pauses/go
    GODEBUG=gctrace=1 go run scan.go ptr
    GODEBUG=gctrace=1 go run scan.go flat

The short one-line version typed in the video: `SUMMARY=1 go run scan.go ptr` and `SUMMARY=1 go run scan.go flat`.

Our run: pointer map 277 MB, one GC cycle about 74 ms. No-pointer map 320 MB, about 1.4 ms.

## Demo 2: request latency while a GC cycle runs (`go/lat2.go`)
20,000 requests per second for 30 s, a GC cycle started at 5, 15 and 25 s. Writes `lat2_<mode>.json` (worst latency per 10 ms).

    go run lat2.go ptr
    go run lat2.go flat

Our runs: pointer cache p99 during GC about 20 to 22 ms (0.11 ms outside GC), total stop-the-world 1.85 ms in 30 s.

## Demo 3: how often does GC run? (`go/lat3.go`)
Small cache, lots of short-lived garbage, no forced GC. Arguments: mode, entries, bytes of garbage per request, ballast MB.

    FORCEGC=0 GOGC=100 go run lat3.go flat 100000 8192
    FORCEGC=0 GOGC=400 go run lat3.go flat 100000 8192
    FORCEGC=0 GOGC=off GOMEMLIMIT=1GiB go run lat3.go flat 100000 8192

Our runs: 113, 29 and 6 GC cycles in 30 s. Each run writes `lat3_<mode>.json`.

## Demo 4: the same load in Rust, no GC (`rust/`)

    cd ../rust
    cargo run --release

Our runs: p99 about 0.04 to 0.05 ms, no periodic spikes. Dropping the whole 5-million-entry map at once took 314 to 397 ms. Writes `lat_rust.json`.

Full numbers: `RESULTS.md`.

## Clean up

Delete the `*.json` files the runs write, and `rust/target/` (the Rust build).
