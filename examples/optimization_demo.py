#!/usr/bin/env python3
"""
Algorithmic Sandbox Demo: Hack → Stream → Judge

Demonstrates the Math-KAT development loop:
  Hack -> Stream -> Judge -> (Keep | RIP OUT)

Compares two prime generator implementations at the dev tier
(100,000 primes). If one produces a wrong hash, it's rejected
instantly — no files, no cleanup, no fear.

Usage:
    PYTHONPATH=src python3 examples/optimization_demo.py
"""

import time
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from math_kat.verifier import StreamingVerifier, ascii_integer_lf
from math_kat.generator import Bound

# Expected hash for A000040 dev tier (100,000 primes)
EXPECTED_DEV = "19778d8659445c92f6f2b1f5deed0932fbd2ab31fe07cc714ef64847eb1a8236"
BOUND = Bound(type="count", value=100_000)


def simple_sieve(limit: int):
    """Baseline generator: bytearray Eratosthenes sieve (skip evens)."""
    if limit < 2:
        return
    yield 2
    if limit < 3:
        return
    sieve = bytearray(b"\x01") * ((limit - 1) // 2)
    p = 3
    while p * p <= limit:
        if sieve[p // 2 - 1]:
            step = p * 2
            start = p * p
            for i in range(start // 2 - 1, len(sieve), step // 2):
                sieve[i] = 0
        p += 2
    for i, is_prime in enumerate(sieve, start=1):
        if is_prime:
            yield 2 * i + 1


def broken_sieve(limit: int):
    """Intentionally broken generator: skips prime 3 (off-by-one)."""
    if limit < 2:
        return
    yield 2
    if limit < 3:
        return
    # BUG: skip marking from 3, start from 5 instead
    sieve = bytearray(b"\x01") * ((limit - 1) // 2)
    p = 5  # should be 3 — this skips prime 3
    while p * p <= limit:
        if sieve[p // 2 - 1]:
            step = p * 2
            start = p * p
            for i in range(start // 2 - 1, len(sieve), step // 2):
                sieve[i] = 0
        p += 2
    # Also fails to yield 3
    for i, is_prime in enumerate(sieve, start=1):
        if is_prime:
            yield 2 * i + 1


def optimized_sieve(limit: int):
    """
    Optimized generator: same algorithm, but uses local variable
    bindings and pre-computed step for ~5-10% speed improvement.
    """
    if limit < 2:
        return
    yield 2
    if limit < 3:
        return
    size = (limit - 1) // 2
    sieve = bytearray(b"\x01") * size
    p = 3
    end = int(limit ** 0.5) + 1
    while p <= end:
        idx = p // 2 - 1
        if sieve[idx]:
            step = p
            start = p * p // 2 - 1
            for i in range(start, size, step):
                sieve[i] = 0
        p += 2
    for i, is_prime in enumerate(sieve, start=1):
        if is_prime:
            yield 2 * i + 1


def test_generator(name, gen_fn, expected, bound):
    """Hack -> Stream -> Judge cycle."""
    print(f"\n  Testing: {name}...")

    # Generate primes up to bound
    limit = 1_300_000  # safe upper bound for 100,000 primes
    stream = gen_fn(limit)

    # Stream directly to SHA-256 (no file, no temp, no cleanup)
    t0 = time.perf_counter()
    verifier = StreamingVerifier(expected, ascii_integer_lf)
    count = 0
    for p in stream:
        verifier.feed(p)
        count += 1
        if count >= bound.value:
            break
    result = verifier.finalize()
    elapsed = (time.perf_counter() - t0) * 1000

    # Judge
    status = "✓ PASS" if result.matched else "✗ FAIL"
    print(f"    {elapsed:7.1f} ms  |  {status}  |  sha256={result.computed_hash[:16]}...")
    return result.matched


def main():
    print("=" * 65)
    print("  Math-KAT Algorithmic Sandbox Demo")
    print("  Hack -> Stream -> Judge -> (Keep | RIP OUT)")
    print("=" * 65)
    print(f"\n  Bound: {BOUND.value:,} primes  (A000040 dev tier)")
    print(f"  Expected SHA256: {EXPECTED_DEV[:16]}...")
    print()

    results = []

    # 1. Baseline
    results.append(test_generator("Standard sieve (baseline)", simple_sieve, EXPECTED_DEV, BOUND))

    # 2. Broken implementation — caught instantly
    results.append(test_generator("Broken sieve (skips prime 3)", broken_sieve, EXPECTED_DEV, BOUND))

    # 3. Optimized — same hash = same math = correct
    results.append(test_generator("Optimized sieve (local bindings)", optimized_sieve, EXPECTED_DEV, BOUND))

    print()
    print("-" * 65)
    passing = sum(results)
    total = len(results)
    print(f"  Results: {passing}/{total} passed")
    print()
    print("  Key takeaway:")
    print("  - Baseline + Optimized: same hash → mathematically identical")
    print("  - Broken: wrong hash → caught in <100ms, zero cleanup")
    print("  - No files written. No temp data. No disk wear.")
    print("=" * 65)


if __name__ == "__main__":
    main()
