# Math-KAT: Mathematical Known Answer Test

Streaming cryptographic verification for OEIS integer sequences.

Math-KAT lets you verify that a sequence generator produces correct output
**without writing any files to disk**.  It streams terms through a SHA-256
hash and compares the result against a stored manifest — a technique borrowed
from KAT (Known Answer Test) vectors in cryptography.

## Quick start

```bash
# Install
pip install -e .

# Verify a sequence (CI smoke tier)
math-kat verify A000040 --tier ci_smoke

# List available sequences and tiers
math-kat list

# Generate a manifest for a new sequence
math-kat generate-manifest A000045 -t ci_smoke count 1000

# Check manifest integrity
math-kat check
```

## Why Math-KAT?

- **No file bloat** — Hash only, no large b-file downloads in CI
- **Streaming** — Verify any size sequence with constant memory
- **Tiered** — `ci_smoke` (<1s), `dev` (<30s), `extended` (<5min), `hpc` (hours)
- **Deterministic** — Same generator + same bound = same hash, always
- **CI-native** — GitHub Actions workflow included

## Core sequences

| OEIS ID   | Name                     | Generator               | Offset |
|-----------|--------------------------|-------------------------|--------|
| A000040   | Prime numbers            | fastsieve subprocess    | 1      |
| A000045   | Fibonacci numbers        | Fast doubling           | 0      |
| A000108   | Catalan numbers          | Binomial coefficient    | 0      |
| A000142   | Factorial numbers        | Iterative               | 0      |
| A000010   | Euler's totient φ(n)     | Linear sieve            | 1      |

## CLI reference

```
math-kat verify [--manifest DIR] [--tier TIER] [--stdin] [--format FMT] [SEQUENCE]
math-kat generate-manifest SEQUENCE -t NAME TYPE VALUE [options]
math-kat list [SEQUENCE]
math-kat check [--manifest DIR] [SEQUENCE]
```

## Format

By default, each term is formatted as ASCII with a trailing LF:

```
term1\nterm2\n...\ntermN\n
```

No trailing newline after the last term.  This matches the OEIS "stripped"
convention.  For b-file compatibility, use `--format bfile_index_value_lf`.

## Architecture

```
┌──────────┐     ┌──────────────┐     ┌──────────────┐
│ Generator │────▶│  Streaming   │────▶│  Verification │
│ (Python)  │     │  SHA-256     │     │  Result       │
└──────────┘     └──────────────┘     └──────────────┘
                        │
                        ▼
                 ┌──────────────┐
                 │   Manifest   │
                 │  (JSON, in   │
                 │   repo)      │
                 └──────────────┘
```

## License

- Code: MIT
- Manifests: CC0 1.0 Universal (public domain)
