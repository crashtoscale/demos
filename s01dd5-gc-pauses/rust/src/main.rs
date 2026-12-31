// OUR DEMO 4: same load in Rust (no GC). 5M Read-State-like entries in a HashMap,
// 20,000 req/s on exact arrival times (spinning producer), 3 workers, latency = done - arrival.
// Then: how long does freeing the whole 5M-entry map take (drop)?
use std::collections::HashMap;
use std::sync::{mpsc, Arc, Mutex};
use std::time::{Duration, Instant};

struct ReadState { _channel_id: i64, last_read: i64, mentions: Box<i32> }

fn main() {
    let n: i64 = 5_000_000;
    let mut m: HashMap<i64, ReadState> = HashMap::with_capacity(n as usize);
    for i in 0..n { m.insert(i, ReadState { _channel_id: i, last_read: i, mentions: Box::new(0) }); }
    let cache = Arc::new(Mutex::new(m));
    let (tx, rx) = mpsc::channel::<(Instant, i64)>();
    let rx = Arc::new(Mutex::new(rx));
    let start = Instant::now() + Duration::from_millis(20);
    let dur = Duration::from_secs(30);
    let mut handles = vec![];
    for _ in 0..3 {
        let rx = rx.clone(); let cache = cache.clone();
        handles.push(std::thread::spawn(move || {
            let mut lat: Vec<(f64, f64)> = Vec::new();
            loop {
                let msg = { rx.lock().unwrap().recv() };
                let (at, key) = match msg { Ok(v) => v, Err(_) => break };
                let mut buf = vec![0u8; 512]; buf[(key % 512) as usize] = 1;
                { let mut c = cache.lock().unwrap(); let r = c.get_mut(&key).unwrap(); r.last_read += 1; *r.mentions = 0; }
                std::hint::black_box(&buf);
                let d = at.elapsed();
                lat.push(((at - start).as_secs_f64() * 1000.0, d.as_secs_f64() * 1e6));
            }
            lat
        }));
    }
    let mut seed: u64 = 1;
    let mut i: u64 = 0;
    loop {
        let at = start + Duration::from_micros(50 * i);
        if at - start >= dur { break; }
        while Instant::now() < at {}
        seed ^= seed << 13; seed ^= seed >> 7; seed ^= seed << 17;
        tx.send((at, (seed % n as u64) as i64)).unwrap();
        i += 1;
    }
    drop(tx);
    let mut all: Vec<(f64, f64)> = vec![];
    for h in handles { all.extend(h.join().unwrap()); }
    let mut l: Vec<f64> = all.iter().map(|x| x.1).collect();
    l.sort_by(|a, b| a.partial_cmp(b).unwrap());
    let q = |p: f64| l[(p * (l.len() - 1) as f64) as usize];
    let avg: f64 = l.iter().sum::<f64>() / l.len() as f64;
    println!("rust n={} avg={:.1}us p50={:.1}us p99={:.1}us p999={:.1}us max={:.1}us", l.len(), avg, q(0.5), q(0.99), q(0.999), l[l.len() - 1]);
    // max per 10 ms window, count windows over 1 ms
    let mut w = vec![0f64; 3000];
    for (t, d) in &all { let b = (*t / 10.0) as usize; if b < 3000 && *d > w[b] { w[b] = *d; } }
    println!("10ms windows with max > 1 ms: {}", w.iter().filter(|x| **x > 1000.0).count());
    let js: Vec<String> = w.iter().map(|x| format!("{:.1}", x)).collect();
    std::fs::write("lat_rust.json", format!("{{\"mode\":\"rust\",\"max_us_per_10ms\":[{}]}}", js.join(","))).unwrap();
    let m = Arc::try_unwrap(cache).ok().unwrap().into_inner().unwrap();
    let t = Instant::now();
    drop(m);
    println!("drop(5M-entry map with Box<i32> per entry) took {:?}", t.elapsed());
}
