"""Measure concurrent TCP transactions; not raw link bandwidth."""
import argparse
import json
import math
import statistics
import time
from concurrent.futures import ThreadPoolExecutor

from .client import request


def benchmark(host, port, requests, workers):
    if requests < 1 or workers < 1:
        raise ValueError("requests and workers must be positive")

    def run(index):
        try:
            return request(host, port, index % 100 + 1)["latency_ms"], None
        except (OSError, ValueError) as exc:
            return None, type(exc).__name__

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(run, range(requests)))
    elapsed = time.perf_counter() - start
    latencies = sorted(value for value, error in results if error is None)
    errors = {}
    for _, error in results:
        if error:
            errors[error] = errors.get(error, 0) + 1
    return {
        "requests": requests, "workers": workers,
        "successes": len(latencies), "failures": requests - len(latencies),
        "success_rate_pct": 100 * len(latencies) / requests,
        "elapsed_s": elapsed, "successful_requests_per_s": len(latencies) / elapsed,
        "median_ms": statistics.median(latencies) if latencies else None,
        "p95_ms": latencies[math.ceil(0.95 * len(latencies)) - 1] if latencies else None,
        "errors": errors,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=7000)
    parser.add_argument("--requests", type=int, default=100)
    parser.add_argument("--workers", type=int, default=10)
    args = parser.parse_args()
    if not 1 <= args.requests <= 100000 or not 1 <= args.workers <= 128:
        parser.error("use 1–100000 requests and 1–128 workers in your authorized lab")
    result = benchmark(args.host, args.port, args.requests, args.workers)
    print(json.dumps(result, indent=2))
    raise SystemExit(bool(result["failures"]))


if __name__ == "__main__":
    main()
