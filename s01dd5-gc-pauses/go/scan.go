// OUR DEMO 1: does the GC cost depend on pointers? Same 5M Read-State-like entries, two layouts.
package main

import (
	"fmt"
	"os"
	"runtime"
	"time"
)

type RSPtr struct {
	ChannelID int64
	LastRead  int64
	Mentions  *int32 // pointer field
}
type RSFlat struct {
	ChannelID int64
	LastRead  int64
	Mentions  int32 // plain value, no pointer
}

func timeGC(label string) {
	var ms runtime.MemStats
	for i := 0; i < 3; i++ { // warm
		runtime.GC()
	}
	var best, sum time.Duration
	for i := 0; i < 5; i++ {
		t := time.Now()
		runtime.GC()
		d := time.Since(t)
		sum += d
		if best == 0 || d < best { best = d }
	}
	runtime.ReadMemStats(&ms)
	if os.Getenv("SUMMARY") == "1" { // short line for the video: same measurement, fewer fields
		fmt.Printf("%s\n  heap %d MB   one GC cycle %.1f ms (avg of 5)\n", label, ms.HeapAlloc>>20, float64(sum/5)/1e6)
		return
	}
	fmt.Printf("%s heap=%dMB gc_wall_avg=%v gc_wall_best=%v numgc=%d pause_total=%v last_pause=%v\n", label, ms.HeapAlloc>>20, sum/5, best, ms.NumGC, time.Duration(ms.PauseTotalNs), time.Duration(ms.PauseNs[(ms.NumGC+255)%256]))
}

func main() {
	n := 5_000_000
	mode := os.Args[1]
	switch mode {
	case "ptr":
		m := make(map[int64]*RSPtr, n)
		for i := 0; i < n; i++ {
			x := int32(0)
			m[int64(i)] = &RSPtr{int64(i), int64(i), &x}
		}
		timeGC("layout A: map[int64]*ReadState, Mentions *int32")
		runtime.KeepAlive(m)
	case "ptrval":
		m := make(map[int64]RSPtr, n)
		for i := 0; i < n; i++ {
			x := int32(0)
			m[int64(i)] = RSPtr{int64(i), int64(i), &x}
		}
		timeGC("val-map-with-ptr-field")
		runtime.KeepAlive(m)
	case "flat":
		m := make(map[int64]RSFlat, n)
		for i := 0; i < n; i++ {
			m[int64(i)] = RSFlat{int64(i), int64(i), 0}
		}
		timeGC("layout B: map[int64]ReadState, no pointers")
		runtime.KeepAlive(m)
	case "none":
		timeGC("empty")
	}
}
