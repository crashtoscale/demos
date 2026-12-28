"""OUR DEMO load generator. mode open: requests at a fixed RATE, latency measured from the time each request
SHOULD have been sent (like wrk2 -R). mode closed: one connection, next request only after the reply,
latency from the actual send (like a simple loop / wrk without -R).
Usage: python3 load.py URL open|closed SECONDS [RATE] [RAW_JSON_OUT]"""
import sys, time, threading, json, urllib.request
sys.path.insert(0, __file__.rsplit('/',1)[0]); from pct import summary
url, mode, secs = sys.argv[1], sys.argv[2], float(sys.argv[3])
lat=[]; lock=threading.Lock()
def get(): urllib.request.urlopen(url, timeout=10).read()
t0=time.perf_counter()
if mode=='closed':
    while time.perf_counter()-t0<secs:
        s=time.perf_counter(); get(); lat.append((time.perf_counter()-s)*1000)
else:
    rate=float(sys.argv[4]); n=int(secs*rate); th=[]
    def one(intended):
        get(); d=(time.perf_counter()-intended)*1000
        with lock: lat.append(d)
    for i in range(n):
        intended=t0+i/rate
        while time.perf_counter()<intended: time.sleep(max(0,intended-time.perf_counter()))
        t=threading.Thread(target=one,args=(intended,)); t.start(); th.append(t)
    for t in th: t.join()
r=summary(lat); r['mode']=mode; r['secs']=secs
if len(sys.argv)>5: json.dump(lat, open(sys.argv[5],'w'))
print(json.dumps({k:(round(v,2) if isinstance(v,float) else v) for k,v in r.items()}))
