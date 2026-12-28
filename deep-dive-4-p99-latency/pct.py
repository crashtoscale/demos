import math
def pct(xs,p):
    s=sorted(xs); k=max(1,math.ceil(p/100*len(s)))   # nearest rank
    return s[k-1]
def summary(xs):
    return dict(n=len(xs),avg=sum(xs)/len(xs),p50=pct(xs,50),p95=pct(xs,95),p99=pct(xs,99),p999=pct(xs,99.9),max=max(xs))
