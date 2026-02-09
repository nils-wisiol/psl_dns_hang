#!/usr/bin/env python3
"""Minimal PSL DNS repro: 1000 queries with hang guard."""

import argparse
import random
import string
import time
from threading import Thread

import psl_dns


def random_domain(suffix: str) -> str:
    return "".join(random.choice(string.ascii_lowercase) for _ in range(16)) + f".{suffix}"


def guarded_psl_lookup(psl: psl_dns.PSL, domain: str, timeout_s: float):
    result: dict[str, object] = {}

    def worker() -> None:
        try:
            result["public_suffix"] = psl.get_public_suffix(domain)
            result["is_public_suffix"] = psl.is_public_suffix(domain)
        except Exception as exc:
            result["error"] = exc

    thread = Thread(target=worker, name="psl_lookup", daemon=True)
    thread.start()
    thread.join(timeout=timeout_s)
    if thread.is_alive():
        return "timeout", None
    if "error" in result:
        return "error", result["error"]
    return "ok", result["public_suffix"]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--resolver", default="127.0.0.1")
    parser.add_argument("--timeout", type=float, default=0.5)
    parser.add_argument("--guard", type=float, default=1.0)
    parser.add_argument("--count", type=int, default=1000)
    parser.add_argument("--suffix", default="test")
    args = parser.parse_args()

    psl = psl_dns.PSL(resolver=args.resolver, timeout=args.timeout)
    ok = 0
    errors = 0
    timeouts = 0
    durations_ms = []

    for i in range(args.count):
        domain = random_domain(args.suffix)
        start = time.monotonic()
        status, payload = guarded_psl_lookup(psl, domain, args.guard)
        elapsed_ms = (time.monotonic() - start) * 1000.0
        durations_ms.append(elapsed_ms)

        if status == "ok":
            ok += 1
            if payload != args.suffix:
                print(f"[{i}] ERROR: {domain} -> {payload!r}")
                errors += 1
        elif status == "timeout":
            timeouts += 1
            print(f"[{i}] TIMEOUT after {elapsed_ms:.1f} ms: {domain}")
        else:
            errors += 1
            print(f"[{i}] ERROR after {elapsed_ms:.1f} ms: {domain} ({type(payload).__name__}: {payload})")

    avg_ms = sum(durations_ms) / len(durations_ms)
    p95_ms = sorted(durations_ms)[int(len(durations_ms) * 0.95) - 1]
    max_ms = max(durations_ms)

    print("---")
    print(f"resolver={args.resolver} timeout={args.timeout} guard={args.guard} count={args.count} suffix={args.suffix}")
    print(f"ok={ok} errors={errors} timeouts={timeouts}")
    print(f"avg_ms={avg_ms:.1f} p95_ms={p95_ms:.1f} max_ms={max_ms:.1f}")

    return 1 if errors or timeouts else 0


if __name__ == "__main__":
    raise SystemExit(main())
