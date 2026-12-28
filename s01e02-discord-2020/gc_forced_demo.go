package main

import (
	"fmt"
	"os"
	"runtime"
	"sort"
	"time"
)

type ReadState struct {
	ChannelID int64
	LastRead  int64
	Mentions  *int32
}

func main() {
	n := 5_000_000
	if len(os.Args) > 1 { fmt.Sscan(os.Args[1], &n) }
	cache := make(map[int64]*ReadState, n)
	for i := 0; i < n; i++ {
		m := int32(0)
		cache[int64(i)] = &ReadState{ChannelID: int64(i), LastRead: int64(i), Mentions: &m}
	}
	runtime.GC()
	fmt.Fprintln(os.Stderr, "cache ready:", n, "read states")
	start := time.Now()
	var lat []time.Duration
	sec := 0
	for time.Since(start) < 330*time.Second {
		t0 := time.Now()
		k := int64(t0.UnixNano() % int64(n))
		rs := cache[k]
		rs.LastRead = t0.UnixNano()
		buf := make([]byte, 64) // small garbage, like a request
		_ = buf
		lat = append(lat, time.Since(t0))
		time.Sleep(200 * time.Microsecond)
		if s := int(time.Since(start).Seconds()); s != sec {
			sort.Slice(lat, func(i, j int) bool { return lat[i] < lat[j] })
			var sum time.Duration
			for _, d := range lat { sum += d }
			p := func(q float64) time.Duration { return lat[int(q*float64(len(lat)-1))] }
			fmt.Printf("t=%3ds n=%d avg=%v p50=%v p99=%v max=%v\n", sec, len(lat), sum/time.Duration(len(lat)), p(.5), p(.99), lat[len(lat)-1])
			lat = lat[:0]; sec = s
		}
	}
}
