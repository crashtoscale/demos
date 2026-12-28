# 80 users a second. Each waits 1 s for an answer, then tries again (3 tries max).
import asyncio, time, json, importlib, collections, config

USERS_PER_SEC, TIMEOUT, MAX_TRIES = 80, 1.0, 3
sent = collections.deque()        # (time, is_retry) in the last second
tot = {"sent": 0, "ok": 0, "failed": 0, "retries": 0}

def retry_allowed():
    now = time.time()
    while sent and sent[0][0] < now - 1: sent.popleft()
    if config.RETRY_BUDGET is None: return True
    retries = sum(r for _, r in sent)
    return (retries + 1) / (len(sent) + 1) <= config.RETRY_BUDGET

async def attempt():
    try:
        r, w = await asyncio.open_connection("127.0.0.1", 8080)
        w.write(b"GET /work HTTP/1.1\r\nHost: x\r\nX-Deadline: %.3f\r\n\r\n" % (time.time() + TIMEOUT))
        await w.drain()
        line = await asyncio.wait_for(r.readline(), TIMEOUT)
        w.close()
        return line.startswith(b"HTTP/1.1 200")
    except Exception:
        try: w.close()
        except Exception: pass
        return False

async def user():
    for n in range(1, MAX_TRIES + 1):
        if n > 1:
            if not retry_allowed(): break
            tot["retries"] += 1
        sent.append((time.time(), n > 1)); tot["sent"] += 1
        if await attempt():
            tot["ok"] += 1; return
    tot["failed"] += 1

async def report():
    last = dict(tot)
    while True:
        await asyncio.sleep(1)
        try: importlib.reload(config)
        except Exception: pass
        d = {k: tot[k] - last[k] for k in tot}; last = dict(tot)
        open("client_stats.json", "w").write(json.dumps(d))
        fail = f"\033[91m{d['failed']:>3}\033[0m" if d['failed'] else f"{0:>3}"
        rt = f"\033[93m{d['retries']:>3}\033[0m" if d['retries'] else f"{0:>3}"
        print(f"sent {d['sent']:>3}/s \033[90m│\033[0m retries {rt}/s \033[90m│\033[0m "
              f"ok \033[96m{d['ok']:>3}\033[0m/s \033[90m│\033[0m failed {fail}/s", flush=True)

async def main():
    asyncio.create_task(report())
    print("80 users/s, timeout 1 s, up to 3 tries", flush=True)
    while True:
        t0 = time.time()
        for _ in range(USERS_PER_SEC // 10):
            asyncio.create_task(user())
        await asyncio.sleep(max(0, 0.1 - (time.time() - t0)))

asyncio.run(main())
