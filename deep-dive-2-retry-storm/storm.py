# Crash to Scale Deep Dive 2, OUR DEMO 3 and 4: a 10-second slowdown, then the server is fine again.
# Does the system come back? Simulation in 10 ms steps. Python 3 standard library only.
#   Server: serves 1,000 requests a second, first come first served, queue has no limit.
#   Users: 800 new requests a second (80% of capacity).
#   Client: waits 1 s for an answer, then gives up on that attempt (the server still works on it later).
#   Trigger: from t=10 s to t=20 s the server serves only 400 a second (say a slow disk). At t=20 s it is fixed.
# Run: python3 storm.py          (retry budget 10%)
#      python3 storm.py 0.5      (try tonight: retry budget 50%)
import heapq, random, sys
from collections import deque

STEP, END = 0.01, 120.0
CAP_OK, CAP_BAD, NEW_PER_SEC = 1000, 400, 800
TIMEOUT, MAX_ATTEMPTS = 1.0, 3
BAD_FROM, BAD_TO = 10.0, 20.0

def run(policy, budget=None, skip_stale=False):
    queue = deque()                    # (sent_at, req_id, attempt)
    timeouts = []                      # heap of (deadline, req_id, attempt)
    later = []                         # heap of (send_at, req_id, attempt) for jittered retries
    random.seed(7)
    state = {}                         # req_id -> [done?, attempts made]
    good, sent, wasted = {}, {}, 0
    win = deque()                      # (time, is_retry) for the retry budget, last 1 s
    win_req = win_retry = 0
    next_id, carry_new, carry_cap = 0, 0.0, 0.0
    steps = int(END / STEP)

    def send(t, rid, attempt, is_retry):
        nonlocal win_req, win_retry
        queue.append((t, rid, attempt)); heapq.heappush(timeouts, (t + TIMEOUT, rid, attempt))
        sec = int(t); sent[sec] = sent.get(sec, 0) + 1
        win.append((t, is_retry)); win_req += 1; win_retry += is_retry
        state[rid][1] = attempt

    for s in range(steps):
        t = round(s * STEP, 2)
        while win and win[0][0] < t - 1.0:
            _, r = win.popleft(); win_req -= 1; win_retry -= r
        carry_new += NEW_PER_SEC * STEP
        while carry_new >= 1:
            carry_new -= 1
            state[next_id] = [False, 0]; send(t, next_id, 1, 0); next_id += 1
        # client side: attempts that waited 1 s with no answer
        while timeouts and timeouts[0][0] <= t:
            _, rid, attempt = heapq.heappop(timeouts)
            st = state[rid]
            if st[0] or st[1] != attempt:
                continue
            if policy == "no retry" or attempt >= MAX_ATTEMPTS:
                st[0] = True                     # user sees an error
                continue
            if budget is not None and win_req and (win_retry + 1) / (win_req + 1) > budget:
                st[0] = True                     # budget used up: fail fast, don't retry
                continue
            if policy == "jitter":
                delay = random.uniform(0, min(8.0, 0.5 * 2 ** attempt))   # backoff + full jitter
                heapq.heappush(later, (t + delay, rid, attempt + 1))
            else:
                send(t, rid, attempt + 1, 1)
        while later and later[0][0] <= t:
            _, rid, attempt = heapq.heappop(later)
            if not state[rid][0]:
                send(t, rid, attempt, 1)
        # server side
        cap = CAP_BAD if BAD_FROM <= t < BAD_TO else CAP_OK
        carry_cap += cap * STEP
        while carry_cap >= 1 and queue:
            carry_cap -= 1
            sent_at, rid, attempt = queue.popleft()
            st = state[rid]
            if skip_stale and t - sent_at > TIMEOUT:
                carry_cap += 1 - 0.02          # server checks the age first: a stale request costs 2% of a real one
                continue
            if not st[0] and st[1] == attempt and t - sent_at <= TIMEOUT:
                st[0] = True; sec = int(t); good[sec] = good.get(sec, 0) + 1
            else:
                wasted += 1                      # answer came too late: nobody is waiting
        if not queue:
            carry_cap = 0.0
    return good, sent, wasted, len(queue)

def recovered_at(good, after=BAD_TO):
    for sec in range(int(after), int(END)):
        if all(good.get(x, 0) >= 780 for x in range(sec, min(sec + 5, int(END)))):
            return sec
    return None

if __name__ != "__main__":
    raise SystemExit
BUDGET = float(sys.argv[1]) if len(sys.argv) > 1 else 0.10
for name, pol, bud, skip in (("no retries", "no retry", None, False),
                       ("3 attempts, retry at once", "retry", None, False),
                       ("3 attempts, backoff + jitter", "jitter", None, False),
                       (f"3 attempts + {BUDGET:.0%} retry budget", "retry", BUDGET, False),
                       ("budget + server skips requests older than 1 s", "retry", BUDGET, True)):
    good, sent, wasted, backlog = run(pol, bud, skip)
    rec = recovered_at(good)
    row = lambda d, ts: " ".join(f"{d.get(x, 0):,}" for x in ts)
    ts = (5, 15, 25, 30, 40, 60, 90, 119)
    print(f"{name:46s} back to normal at: {'t=' + str(rec) + ' s' if rec is not None else 'never (by t=120 s)'}   queue at t=120 s: {backlog:,}   answers nobody waited for: {wasted:,}")
    print(f"{'':46s} at t = {' '.join(str(x) for x in ts)} s")
    print(f"{'':46s} requests sent per second: {row(sent, ts)}")
    print(f"{'':46s} good answers per second:  {row(good, ts)}")
