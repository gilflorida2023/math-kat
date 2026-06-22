# The Algorithmic Sandbox Loop

## Why "Fail-Fast, Iterate-Faster"?

In the software industry, the earlier a bug is caught, the cheaper it is to fix.
Math-KAT removes the **file-system tax** from verification, making the cost of
running a massive test practically zero.

### Traditional Validation Loop

```
Write Code → Generate for Hours → Write TBs to Disk →
    Hash File (minutes) → Compare →
        Mismatch? → Delete TBs of temp data → Fix Bug → Repeat
```

Costs that accumulate every iteration:

| Resource | Per Iteration | Over 100 Iterations |
|----------|---------------|---------------------|
| SSD writes | 5 GB | 500 GB (years of endurance) |
| CI time | 5 minutes | 8+ hours |
| Human wait | 5 minutes | 8+ hours |
| Temp data cleanup | Manual | Repeated disk management |

### Math-KAT Validation Loop

```
Hack → Stream → Judge → (✓ Keep & Benchmark | ✗ RIP OUT Instantly)
```

Costs:

| Resource | Per Iteration | Over 100 Iterations |
|----------|---------------|---------------------|
| SSD writes | **0 bytes** | **0 bytes** |
| CI time | **<1 second** | **<2 minutes** |
| Human wait | **Instant** | **0** |
| Temp data cleanup | **None** | **None** |

## The Sandbox Loop in Detail

### Hack

Modify a generator — change a bit-shift operation, unroll a loop, replace a
sieve algorithm, or rewrite in a different language. Because validation is
instant, **you never fear breaking things**.

### Stream

Pipe the generator output directly into the `StreamingVerifier`:

```python
# No file, no temp, no cleanup
verifier = StreamingVerifier(expected_hash="abc...")
result = verifier.feed_stream(generator.generate(bound))
```

The verifier accumulates a SHA-256 digest incrementally using 64 KB of
buffer memory — regardless of how large the sequence grows.

### Judge

- **✓ Hash Matches?** Keep the change, benchmark the speed, commit.
- **✗ Hash Mismatches?** Reject immediately. No cleanup required. No
  half-terabyte corrupted files sitting on your desktop. The change is
  proven mathematically incorrect by definition.

## Fearless Optimization Examples

| Optimization | Risk | Benefit | Math-KAT Safety |
|-------------|------|---------|-----------------|
| Swap wheel-30 for wheel-210 sieve | Off-by-one in wheel index | 2× speed | Instant hash mismatch detection |
| Enable `-O3 -march=native` | Compiler bug introduces wrong output | 20% faster | Same hash = same math |
| Rewrite sieve in Rust/C | Translation error in edge cases | 10-100× faster | Same hash = correct |
| Experiment with SIMD | Lane overflow | Vector throughput | Bisect to exact failing term |
| Cache-line alignment | Wrong struct layout | L1 cache efficiency | Instant PASS/FAIL |

## The Hardware Economics

| Resource | Traditional | Math-KAT | Improvement |
|----------|-------------|----------|-------------|
| **SSD endurance** | GB–TB per verify | 0 bytes | Infinite (no wear) |
| **Peak RAM** | File buffer (GB) | 64 KB | 99.9% reduction |
| **CPU utilization** | I/O bound (waiting on storage) | 100% on math | Full utilization |
| **Iteration time** | Minutes–hours | Milliseconds–seconds | 100-1000× faster |
| **CI cost per run** | Storage + compute minutes | Compute only | ~10× cheaper |

## Summary

Math-KAT converts sequence verification from a **slow, heavy chore** into an
**instantaneous, disposable sanity check**. You treat your code like clay —
molding, morphing, and ripping pieces out until it's perfectly optimized and
mathematically flawless.

> **The disk is the bottleneck. The hash is the judge. The algorithm is clay.**
