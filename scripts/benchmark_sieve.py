#!/usr/bin/env python3
"""Benchmark A000040 prime generator: file I/O vs streaming SHA-256."""

import time
import hashlib
import tempfile
import os
from math_kat.generators.primes import PrimeGenerator
from math_kat.generator import Bound
from math_kat.verifier import StreamingVerifier, ascii_integer_lf

TIERS = {
    "ci_smoke": (1000, "18ac898998c81cb9eb52d37be6cd452a3b19babedbdd5cc6e8ffff20e7c2b048"),
    "dev":      (100000, "19778d8659445c92f6f2b1f5deed0932fbd2ab31fe07cc714ef64847eb1a8236"),
}

gen = PrimeGenerator()

print(f"{'Tier':12} {'Primes':>8} {'File I/O':>10} {'Streaming':>10} {'Speedup':>8}  Hash Match")
print("-" * 62)
print()

for name, (count, expected) in TIERS.items():
    bound = Bound(type="count", value=count)
    ftimes, stims = [], []

    for _ in range(5):
        # --- File I/O ---
        t0 = time.perf_counter()
        with tempfile.NamedTemporaryFile(mode="w", delete=False) as f:
            for p in gen.generate(bound):
                f.write(f"{p}\n")
        with open(f.name, "rb") as f:
            file_hash = hashlib.sha256(f.read()).hexdigest()
        t1 = time.perf_counter()
        ftimes.append(t1 - t0)
        os.unlink(f.name)
        gen2 = PrimeGenerator()
        # --- Streaming ---
        t0 = time.perf_counter()
        verifier = StreamingVerifier(expected, ascii_integer_lf)
        result = verifier.feed_stream(gen2.generate(bound))
        t1 = time.perf_counter()
        stims.append(t1 - t0)

    ft = sorted(ftimes)[2]
    st = sorted(stims)[2]
    sp = ft / st if st > 0 else float("inf")
    match = "✓" if result.matched else "✗"

    print(f"{name:12} {count:>8,}  {ft*1000:>8.2f}ms {st*1000:>8.2f}ms  {sp:>6.2f}x  {match}")

print()
print("Hash validation:")
print(f"  File I/O:   {file_hash}")
print(f"  Streaming:  {result.computed_hash}")
print(f"  Expected:   {expected}")
