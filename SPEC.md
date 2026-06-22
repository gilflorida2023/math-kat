# Math-KAT Specification v1.0

## Design Principles

1. **Zero Disk I/O** — Verification runs at RAM speed, not storage speed.
   No files are written; no SSD endurance is consumed.
2. **Deterministic** — Same generator + same bound = identical hash, always.
   No randomness, no platform dependence.
3. **Tiered** — Right-size verification to your time budget. `min` (<1 ms)
   to `hpc` (hours), all from the same streaming pipeline.
4. **Checkpointable** — Emit intermediate hashes at configurable term
   boundaries to bisect failures in large runs.
5. **Composable** — Any generator pipes into the verifier, whether it is
   Python, a C subprocess, or stdin from any language.

## 1. Overview

Math-KAT (Mathematical Known Answer Test) is a format and toolkit for
cryptographic verification of integer sequence generators.  It uses
SHA-256 hashes of streaming ASCII integer representations to detect
regressions in sequence generation without materializing files.

## 2. Hash computation

### 2.1 Input format

Each term is written as its decimal ASCII representation, followed by a
single LF byte (`0x0A`).  The hash input for a sequence of terms
`t1, t2, ..., tN` is:

```
bytes(t1) || "\n" || bytes(t2) || "\n" || ... || bytes(tN) || "\n"
```

There is no trailing newline after the last term.  The representation
uses no leading zeros, no whitespace padding, and no separators other
than the single LF between terms.

### 2.2 Hash algorithm

SHA-256 as defined in FIPS 180-4.  The digest is encoded as 64
lowercase hex characters.

### 2.3 Example

For the first 5 primes `[2, 3, 5, 7, 11]`:

```
Input bytes:  2\n3\n5\n7\n11\n
SHA-256:      c45629c4c063882919fde75c320a5c5f3181ecac2e6d2f9c87bd8607546a1394
```

### 2.4 Checkpoint hashes

Generators MAY emit snapshot hashes at term boundaries.  A checkpoint
hash is the SHA-256 of all terms processed so far (using the same
formatting rules).  Checkpoints enable bisecting large runs to find the
exact term where a hash diverges.

## 3. Manifest format

Manifests are JSON files with the following schema:

```json
{
  "manifest_version": "1.0",
  "oeis_id": "A000040",
  "sequence_name": "Prime numbers",
  "formatting_spec": "ascii_integer_lf",
  "offset": 1,
  "verification_tiers": [
    {
      "tier": "ci_smoke",
      "bound": {"type": "count", "value": 1000},
      "sha256": "abcdef0123456789...",
      "total_terms": 1000
    }
  ],
  "checkpoint_hashes": {
    "500": "checkpoint_hash_at_500_terms"
  },
  "generation": {
    "tool": "math-kat",
    "version": "1.0.0",
    "generated_at_utc": "2026-06-21T12:00:00+00:00"
  },
  "oeis_metadata": {
    "name": "Prime numbers",
    "offset": 1,
    "references": ["https://oeis.org/A000040"]
  }
}
```

### 3.1 Tier names

- `ci_smoke`: Fewer than 10,000 terms, completes in <1 second
- `dev`: Up to 100,000 terms, completes in <30 seconds
- `extended`: Up to 1,000,000 terms, completes in <5 minutes
- `hpc`: Unlimited, for long-running verification

### 3.2 Bound types

- `count`: Generate the first `value` terms (e.g., first 1000 primes)
- `upper_limit`: Generate all terms ≤ `value` (e.g., all primes ≤ 10⁶)

## 4. Verification procedure

1. Load the manifest for the sequence.
2. Select the desired tier by name.
3. Create a SHA-256 context.
4. For each term produced by the generator:
   a. Format as ASCII decimal + LF.
   b. Feed into SHA-256 context.
5. Compare the final hex digest against the stored `sha256`.
6. Report pass/fail.

## 5. Reference generators

| OEIS ID   | Algorithm              | Complexity |
|-----------|------------------------|------------|
| A000040   | Wheel 30 sieve / fastsieve | O(n log log n) |
| A000045   | Fast doubling          | O(log n)   |
| A000108   | Binomial coefficient   | O(n²)      |
| A000142   | Iterative             | O(n)       |
| A000010   | Linear sieve          | O(n)       |

## 6. CI/CD integration

A GitHub Actions workflow verifies all `ci_smoke` tiers on every push
and pull request.  On release, all manifests are regenerated and
committed.

## 7. Security considerations

- SHA-256 is collision-resistant; two generators producing different
  sequences for the same bound will (with overwhelming probability)
  produce different hashes.
- The ASCII+LF format is unambiguous for non-negative integers.
  Negative integers are not supported in this version.

## 8. Versioning

Manifests use semver-compatible version strings.  A change to the
formatting spec requires a major version bump of the manifest version.
