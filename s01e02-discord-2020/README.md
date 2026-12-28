# Episode 2: Discord 2020, garbage collector pauses

OUR DEMO: a Go program keeps millions of small read-state entries in a map and forces garbage collection, so you can see how pause time grows with heap size.

- `gc_forced_demo.go`: the demo (argument = number of entries, default 5,000,000)
- `gctrace_1M.txt`, `gctrace_5M.txt`: GODEBUG=gctrace=1 output for 1M and 5M entries
- `latency_5M.txt`: latency output for 5M entries

Run: `GODEBUG=gctrace=1 go run gc_forced_demo.go 5000000`
