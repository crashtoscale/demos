// OUR DEMO 2 (v2): request latency while a GC cycle runs.
// 5M-entry cache. One producer emits a request every 50 us (20,000 req/s) on exact times (spin, no sleep);
// 3 workers serve them: cache lookup + update + a 512 B short-lived buffer.
// Latency = done - time the request arrived (queue wait + service). A GC cycle is started at t=5,15,25 s.
package main

import (
	"fmt"
	"math/rand"
	"os"
	"runtime"
	"sort"
	"sync"
	"sync/atomic"
	"time"
	"encoding/json"
	"runtime/metrics"
)

type RSPtr struct{ ChannelID, LastRead int64; Mentions *int32 }
type RSFlat struct{ ChannelID, LastRead int64; Mentions int32 }

var n int64 = 5_000_000
var inGC atomic.Bool
var sink atomic.Uint64

type req struct{ at time.Time; key int64 }
type rec struct{ AtMs float64; LatUs float64; GC bool }

func main() {
	mode := os.Args[1]
	bufSize := 512
	if len(os.Args) > 2 { fmt.Sscan(os.Args[2], &n); fmt.Sscan(os.Args[3], &bufSize) }
	var ballast []byte
	if len(os.Args) > 4 { var mb int; fmt.Sscan(os.Args[4], &mb); ballast = make([]byte, mb<<20) }
	defer runtime.KeepAlive(ballast)
	forceGC := os.Getenv("FORCEGC") != "0"
	var get func(k int64) uint64
	var mu sync.Mutex
	switch mode {
	case "ptr":
		m := make(map[int64]*RSPtr, n)
		for i := int64(0); i < n; i++ { x := int32(0); m[int64(i)] = &RSPtr{int64(i), int64(i), &x} }
		get = func(k int64) uint64 { mu.Lock(); r := m[k]; r.LastRead++; *r.Mentions = 0; v := uint64(r.LastRead); mu.Unlock(); return v }
	case "flat":
		m := make(map[int64]RSFlat, n)
		for i := int64(0); i < n; i++ { m[int64(i)] = RSFlat{int64(i), int64(i), 0} }
		get = func(k int64) uint64 { mu.Lock(); r := m[k]; r.LastRead++; r.Mentions = 0; m[k] = r; mu.Unlock(); return uint64(r.LastRead) }
	}
	runtime.GC()
	ch := make(chan req, 1<<20)
	start := time.Now().Add(20 * time.Millisecond)
	dur := 30 * time.Second
	recs := make([][]rec, 3)
	var wg sync.WaitGroup
	for w := 0; w < 3; w++ {
		wg.Add(1)
		go func(w int) {
			defer wg.Done()
			for r := range ch {
				buf := make([]byte, bufSize)
				buf[r.key%int64(bufSize)] = 1
				sink.Add(get(r.key) + uint64(buf[0]))
				d := time.Since(r.at)
				recs[w] = append(recs[w], rec{float64(r.at.Sub(start).Microseconds()) / 1000, float64(d.Nanoseconds()) / 1000, inGC.Load()})
			}
		}(w)
	}
	gcLog := []string{}
	go func() {
		if !forceGC { return }
		for _, at := range []time.Duration{5, 15, 25} {
			time.Sleep(time.Until(start.Add(at * time.Second)))
			inGC.Store(true); t := time.Now()
			runtime.GC()
			inGC.Store(false)
			gcLog = append(gcLog, fmt.Sprintf("gc at %v took %v", at*time.Second, time.Since(t)))
		}
	}()
	rng := rand.New(rand.NewSource(1))
	for i := 0; ; i++ {
		at := start.Add(time.Duration(i) * 50 * time.Microsecond)
		if at.Sub(start) >= dur { break }
		for time.Now().Before(at) {}
		ch <- req{at, rng.Int63n(n)}
	}
	close(ch)
	wg.Wait()
	var all []rec
	for _, rs := range recs { all = append(all, rs...) }
	var a, g, ng []float64
	for _, r := range all { a = append(a, r.LatUs); if r.GC { g = append(g, r.LatUs) } else { ng = append(ng, r.LatUs) } }
	pr := func(name string, l []float64) {
		if len(l) == 0 { return }
		sort.Float64s(l)
		q := func(p float64) float64 { return l[int(p*float64(len(l)-1))] }
		s := 0.0; for _, x := range l { s += x }
		fmt.Printf("%-10s n=%7d avg=%8.1fus p50=%8.1fus p99=%8.1fus p999=%8.1fus max=%8.1fus\n", name, len(l), s/float64(len(l)), q(.5), q(.99), q(.999), l[len(l)-1])
	}
	fmt.Println("mode", mode, gcLog)
	pr("all", a); pr("during-GC", g); pr("no-GC", ng)
	{ var ms runtime.MemStats; runtime.ReadMemStats(&ms); fmt.Printf("GC cycles in 30 s: %d (%.1f per second)\n", ms.NumGC, float64(ms.NumGC)/30) }
	// per-10ms max series around each GC for charts
	sort.Slice(all, func(i, j int) bool { return all[i].AtMs < all[j].AtMs })
	series := map[int]float64{}
	for _, r := range all { b := int(r.AtMs / 10); if r.LatUs > series[b] { series[b] = r.LatUs } }
	out := []float64{}
	for b := 0; b < int(dur/time.Millisecond)/10; b++ { out = append(out, series[b]) }
	js, _ := json.Marshal(map[string]interface{}{"mode": mode, "gc": gcLog, "max_us_per_10ms": out})
	os.WriteFile("lat2_"+mode+".json", js, 0644)
	names := []string{"/cpu/classes/gc/mark/assist:cpu-seconds", "/cpu/classes/gc/mark/dedicated:cpu-seconds", "/cpu/classes/gc/mark/idle:cpu-seconds", "/cpu/classes/gc/pause:cpu-seconds", "/cpu/classes/gc/total:cpu-seconds", "/cpu/classes/user:cpu-seconds"}
	ss := make([]metrics.Sample, len(names)); for i := range names { ss[i].Name = names[i] }
	metrics.Read(ss)
	for _, x := range ss { fmt.Printf("%s=%.3f ", x.Name, x.Value.Float64()) }
	fmt.Println()
	var ms runtime.MemStats; runtime.ReadMemStats(&ms)
	fmt.Println("pause_total", time.Duration(ms.PauseTotalNs), "heap MB", ms.HeapAlloc>>20, "numgc", ms.NumGC)
}
