"""Traffic generator for the Lab 9 incident drill (standard library only).

    python tests/simulate_load.py --target http://localhost/events/ --rate 50 --inject-errors

Errors need a backend started with ENABLE_FAULT_INJECTION=true.
Stop with Ctrl+C.
"""
import argparse
import random
import threading
import time
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

REPORT_EVERY = 5
MAX_WORKERS = 50


def parse_args():
    parser = argparse.ArgumentParser(description="Simulate API traffic")
    parser.add_argument("--target", default="http://localhost/events/")
    parser.add_argument("--rate", type=float, default=50, help="requests per second")
    parser.add_argument("--inject-errors", action="store_true",
                        help="ask the backend to fail on some requests")
    parser.add_argument("--error-ratio", type=float, default=0.3,
                        help="share of requests that should fail (0 to 1)")
    parser.add_argument("--duration", type=float, default=None,
                        help="seconds to run (default: until Ctrl+C)")
    args = parser.parse_args()
    if args.rate <= 0:
        parser.error("--rate must be greater than 0")
    if not 0 <= args.error_ratio <= 1:
        parser.error("--error-ratio must be between 0 and 1")
    return args


class Stats:
    def __init__(self):
        self.lock = threading.Lock()
        self.codes = Counter()
        self.latencies = []

    def add(self, code, seconds):
        with self.lock:
            self.codes[code] += 1
            self.latencies.append(seconds)

    def report(self, elapsed):
        with self.lock:
            codes = dict(self.codes)
            latencies = sorted(self.latencies)
        total = len(latencies)
        if not total:
            return
        errors = sum(n for code, n in codes.items()
                     if isinstance(code, int) and code >= 500)
        p95 = latencies[int(0.95 * (total - 1))] * 1000
        print(f"[{elapsed:5.0f}s] sent={total} rate={total / elapsed:.1f}/s "
              f"5xx={errors / total:.1%} p95={p95:.0f}ms {codes}", flush=True)


def send(target, inject, stats):
    headers = {"X-Inject-Error": "true"} if inject else {}
    started = time.perf_counter()
    try:
        request = urllib.request.Request(target, headers=headers)
        with urllib.request.urlopen(request, timeout=10) as response:
            response.read()
            code = response.status
    except urllib.error.HTTPError as error:
        error.close()
        code = error.code
    except OSError:
        code = "unreachable"
    stats.add(code, time.perf_counter() - started)


def main():
    args = parse_args()
    stats = Stats()
    slots = threading.Semaphore(MAX_WORKERS * 2)  # avoids an endless backlog
    start = next_send = time.perf_counter()
    next_report = start + REPORT_EVERY
    print(f"Sending {args.rate:g} req/s to {args.target} "
          f"(errors: {'on' if args.inject_errors else 'off'}). Ctrl+C to stop.")

    pool = ThreadPoolExecutor(max_workers=MAX_WORKERS)
    try:
        while args.duration is None or time.perf_counter() - start < args.duration:
            inject = args.inject_errors and random.random() < args.error_ratio
            slots.acquire()
            future = pool.submit(send, args.target, inject, stats)
            future.add_done_callback(lambda _: slots.release())

            now = time.perf_counter()
            if now >= next_report:
                stats.report(now - start)
                next_report += REPORT_EVERY
            next_send = max(next_send + 1 / args.rate, now - 1)
            time.sleep(max(0, next_send - now))
    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        pool.shutdown(wait=True, cancel_futures=True)
        stats.report(time.perf_counter() - start)


if __name__ == "__main__":
    main()
