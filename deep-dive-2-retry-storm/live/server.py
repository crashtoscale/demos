# A real HTTP server that can do 100 requests a second.
# GET /work -> joins the queue.  GET /slow -> slow disk for 8 s (40/s).
import asyncio, json, time, importlib, config

CAP, SLOW_CAP, SLOW_FOR = 100, 40, 8.0
queue = asyncio.Queue()
stats = {"arrived": 0, "served": 0, "too_late": 0, "skipped": 0}
slow_until = 0.0

def cap_now():
    return SLOW_CAP if time.time() < slow_until else CAP

async def worker():
    budget = 0.0
    while True:
        await asyncio.sleep(0.01)
        budget += cap_now() * 0.01
        while budget >= 1 and not queue.empty():
            fut, deadline = queue.get_nowait()
            expired = time.time() > deadline
            if expired and config.DROP_EXPIRED:
                stats["skipped"] += 1
                budget -= 0.02                 # checking the deadline costs 2%
                fut.set_result(False)
                continue
            budget -= 1
            if expired:
                stats["too_late"] += 1         # did the work, but the client already left
            else:
                stats["served"] += 1
            fut.set_result(not expired)
        if queue.empty():
            budget = min(budget, 1.0)

async def handle(reader, writer):
    global slow_until
    try:
        line = await reader.readline()
        headers = {}
        while (h := await reader.readline()) not in (b"\r\n", b""):
            k, _, v = h.decode().partition(":")
            headers[k.strip().lower()] = v.strip()
        path = line.split()[1].decode() if line else "/"
        if path == "/slow":
            slow_until = time.time() + SLOW_FOR
            body = b"disk is slow for 8 s\n"
        elif path == "/stats":
            body = json.dumps({**stats, "queue": queue.qsize(), "cap": cap_now()}).encode()
        else:
            stats["arrived"] += 1
            fut = asyncio.get_running_loop().create_future()
            deadline = float(headers.get("x-deadline", time.time() + 1))
            queue.put_nowait((fut, deadline))
            body = b"ok\n" if await fut else b"expired\n"
        writer.write(b"HTTP/1.1 200 OK\r\nContent-Length: %d\r\nConnection: close\r\n\r\n" % len(body) + body)
        await writer.drain()
    except Exception:
        pass
    finally:
        writer.close()

async def report():
    last = dict(stats); was = CAP
    while True:
        await asyncio.sleep(1)
        if cap_now() != was:
            was = cap_now()
            print("\033[93m── disk slow: capacity 40/s ──\033[0m" if was < CAP else
                  "\033[96m── disk fixed: capacity back to 100/s ──\033[0m", flush=True)
        try: importlib.reload(config)
        except Exception: pass
        d = {k: stats[k] - last[k] for k in stats}; last = dict(stats)
        late = f"\033[91m{d['too_late']:>3}\033[0m" if d['too_late'] else f"{0:>3}"
        capc = "\033[93m" if cap_now() < CAP else ""
        print(f"{capc}cap {cap_now():>3}/s\033[0m \033[90m│\033[0m in {d['arrived']:>3}/s \033[90m│\033[0m "
              f"ok \033[96m{d['served']:>3}\033[0m/s \033[90m│\033[0m late {late}/s \033[90m│\033[0m "
              f"queue {queue.qsize():>5,}", flush=True)

async def main():
    srv = await asyncio.start_server(handle, "127.0.0.1", 8080, backlog=4096)
    print("server up on port 8080, capacity 100 requests/s", flush=True)
    await asyncio.gather(srv.serve_forever(), worker(), report())

asyncio.run(main())
