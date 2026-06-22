# verify_stream.py
# Math-KAT sample: Python generator → streaming SHA-256 verification
#
# Usage: PYTHONPATH=src python3 verify_stream.py

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from math_kat.verifier import StreamingVerifier, ascii_integer_lf
from math_kat.generator import Bound
from math_kat.generators.primes import PrimeGenerator

EXPECTED = {
    "min":       "5991e67de21b5e0aac4191be06e69b5e32e8431858a108c4029906aaa96a1371",
    "ci_smoke":  "18ac898998c81cb9eb52d37be6cd452a3b19babedbdd5cc6e8ffff20e7c2b048",
    "dev":       "19778d8659445c92f6f2b1f5deed0932fbd2ab31fe07cc714ef64847eb1a8236",
}

# Any generator works — swap PrimeGenerator for any SequenceGenerator
gen = PrimeGenerator()
for tier, count in [("min", 100), ("ci_smoke", 1000), ("dev", 100_000)]:
    bound = Bound(type="count", value=count)
    verifier = StreamingVerifier(EXPECTED[tier], ascii_integer_lf)
    result = verifier.feed_stream(gen.generate(bound))
    status = "✓ PASS" if result.matched else "✗ FAIL"
    print(f"A000040 {tier:10s}  {count:>7,} primes  {status}  sha256={result.computed_hash[:16]}...")
