"""OUR SIMULATIONS (Python 3.13 stdlib, seed 7). Output: sims_output.json
merge: why you cannot average p99 across servers.
fanout: one slow leaf in 100 (Dean & Barroso's 10 ms / 1 s example).
hedge: send a second copy after the p95 time, take the first reply."""
import random, json, math, sys
sys.path.insert(0, __file__.rsplit('/',1)[0]); from pct import pct
R=random.Random(7); out={}
def leaf():  # one server call: usually ~10 ms, 1% of calls hit a 1,000 ms pause
    return 1000.0 if R.random()<0.01 else R.uniform(8,12)
# merge
A=[300.0 if i<180 else R.uniform(3,6) for i in range(9000)]   # 9,000 req, 2% hit a 300 ms pause
B=[R.uniform(3,6) for i in range(1000)]
out['merge']=dict(A_n=9000,A_slow=180,A_p99=pct(A,99),B_n=1000,B_p99=round(pct(B,99),2),avg_of_p99=round((pct(A,99)+pct(B,99))/2,2),
  true_p99=pct(A+B,99),slow_share=180/10000, requests_between_10_and_290ms=sum(1 for x in A+B if 10<x<290))
# fanout
N=100000; fo={}
for k in (1,10,100):
    users=[max(leaf() for _ in range(k)) for _ in range(N)]
    fo[k]=dict(over_1s=round(sum(1 for u in users if u>=1000)/N*100,2),p50=round(pct(users,50),1),p99=round(pct(users,99),1),
      math=round((1-0.99**k)*100,1))
out['fanout']=fo
# hedge (single call and fan-out 100)
def call(hedge_after=None):
    a=leaf()
    if hedge_after is None or a<=hedge_after: return a,1
    b=hedge_after+leaf(); return min(a,b),2
base=[leaf() for _ in range(100000)]; p95=pct(base,95)
h=[call(p95) for _ in range(100000)]
out['hedge']=dict(p95_ms=round(p95,2),no_hedge_p99=round(pct(base,99),1),no_hedge_p999=round(pct(base,99.9),1),
  hedge_p99=round(pct([x for x,_ in h],99),1),hedge_p999=round(pct([x for x,_ in h],99.9),1),
  extra_requests_pct=round((sum(n for _,n in h)-len(h))/len(h)*100,2))
users=[]; sent=0
for _ in range(20000):
    rs=[call(p95) for _ in range(100)]; users.append(max(x for x,_ in rs)); sent+=sum(n for _,n in rs)
out['hedge_fanout100']=dict(over_1s=round(sum(1 for u in users if u>=1000)/len(users)*100,2),p50=round(pct(users,50),1),
  p99=round(pct(users,99),1),extra_requests_pct=round((sent-2000000)/2000000*100,2))
json.dump(out,open(__file__.rsplit('/',1)[0]+'/sims_output.json','w'),indent=1); print(json.dumps(out,indent=1))
