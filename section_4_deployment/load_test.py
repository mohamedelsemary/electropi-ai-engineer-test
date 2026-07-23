import argparse
import asyncio
import statistics
import time

import httpx

PROMPT = "Explain in one short paragraph why caching improves API latency."


async def timed_request(client: httpx.AsyncClient, url: str) -> dict:
    start = time.perf_counter()
    ttft = None
    async with client.stream(
        "POST", f"{url}/generate/stream", json={"prompt": PROMPT}
    ) as resp:
        async for chunk in resp.aiter_bytes():
            if chunk and ttft is None:
                ttft = time.perf_counter() - start
    total = time.perf_counter() - start
    return {"ttft": ttft, "total": total}


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://localhost:8000")
    parser.add_argument("--concurrency", type=int, default=10)
    args = parser.parse_args()

    async with httpx.AsyncClient(timeout=120.0) as client:
        start = time.perf_counter()
        results = await asyncio.gather(
            *[timed_request(client, args.url) for _ in range(args.concurrency)]
        )
        wall_clock = time.perf_counter() - start

    ttfts = [r["ttft"] for r in results if r["ttft"] is not None]
    totals = [r["total"] for r in results]

    print(f"Concurrency: {args.concurrency}")
    print(f"Wall-clock time for all requests: {wall_clock:.2f}s")
    print()
    print("Time-to-first-token (s):")
    print(f"  min={min(ttfts):.3f}  avg={statistics.mean(ttfts):.3f}  max={max(ttfts):.3f}")
    print()
    print("Total request latency (s):")
    print(f"  min={min(totals):.3f}  avg={statistics.mean(totals):.3f}  max={max(totals):.3f}")


if __name__ == "__main__":
    asyncio.run(main())