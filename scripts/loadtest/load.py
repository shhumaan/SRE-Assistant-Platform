"""
Small load test for AutoSRE read endpoints (needs `pip install httpx`).

    AUTOSRE_API_KEY=... python3 scripts/loadtest/load.py

Environment variables:
  AUTOSRE_API_KEY  API key for the backend            (default: dev-test-key-12345)
  BACKEND_URL      backend base URL                   (default: http://127.0.0.1:8000)
  FRONTEND_URL     frontend base URL for proxy tests  (default: http://127.0.0.1:3000)
  LOAD_SECONDS     seconds per step                   (default: 6)

Run the load generator on a DIFFERENT machine than the server if you can. A single
Python process cannot send more than about 1,500-2,000 requests per second, and it
shares CPU with the server when both run on one machine. For higher rates use
Apache Bench:  ab -n 20000 -c 50 -H "X-API-Key: $KEY" "$BACKEND_URL/api/v1/incidents?page=1&page_size=20"
Never point this at a production system. Do not test the LLM endpoints with it
(they cost money and are rate limited to 5 per minute per client IP).
"""
import asyncio
import os
import time

import httpx

KEY = {"X-API-Key": os.environ.get("AUTOSRE_API_KEY", "dev-test-key-12345")}
BE = os.environ.get("BACKEND_URL", "http://127.0.0.1:8000")
FE = os.environ.get("FRONTEND_URL", "http://127.0.0.1:3000")

async def worker(client, url, headers, stop_at, lat, codes):
    while time.perf_counter() < stop_at:
        t0 = time.perf_counter()
        try:
            r = await client.get(url, headers=headers)
            code = r.status_code
        except Exception as e:
            code = type(e).__name__
        lat.append(time.perf_counter() - t0)
        codes[code] = codes.get(code, 0) + 1

async def run(name, url, headers, conc, secs):
    lat, codes = [], {}
    limits = httpx.Limits(max_connections=conc, max_keepalive_connections=conc)
    async with httpx.AsyncClient(limits=limits, timeout=30) as client:
        stop_at = time.perf_counter() + secs
        t0 = time.perf_counter()
        await asyncio.gather(*[worker(client, url, headers, stop_at, lat, codes) for _ in range(conc)])
        elapsed = time.perf_counter() - t0
    lat.sort()
    n = len(lat)
    pct = lambda p: lat[min(n - 1, int(n * p))] * 1000
    ok = codes.get(200, 0)
    print(f"{name:34s} c={conc:<4d} rps={ok/elapsed:8.1f}  p50={pct(.50):7.1f}ms p95={pct(.95):7.1f}ms p99={pct(.99):7.1f}ms  codes={codes}", flush=True)

async def main():
    async with httpx.AsyncClient(timeout=20) as c:
        items = (await c.get(f"{BE}/api/v1/incidents?page=1&page_size=1", headers=KEY)).json()["items"]
        iid = items[0]["id"]
        total = (await c.get(f"{BE}/api/v1/incidents?page=1&page_size=1", headers=KEY)).json()["total"]
    print(f"incidents in DB: {total}; test incident {iid}\n")
    secs = int(os.environ.get('LOAD_SECONDS', '6'))
    plan = [
        ("backend GET /health", f"{BE}/health", {}),
        ("backend GET /incidents (list 20)", f"{BE}/api/v1/incidents?page=1&page_size=20", KEY),
        ("backend GET /incidents/{id}", f"{BE}/api/v1/incidents/{iid}", KEY),
        ("backend GET /approvals/pending", f"{BE}/api/v1/approvals/pending", KEY),
    ]
    for name, url, h in plan:
        for conc in (1, 10, 50, 200):
            await run(name, url, h, conc, secs)
        print()
    for conc in (10, 50):
        await run("via Next proxy GET /incidents", f"{FE}/api/incidents?page=1&page_size=20", {}, conc, secs)
    print()
    for conc in (50,):
        await run("via Next proxy GET /health-less page /", f"{FE}/", {}, conc, secs)

asyncio.run(main())
