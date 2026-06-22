"""math-kat: Streaming cryptographic verification for mathematical sequences.

Math-KAT (Mathematical Known Answer Test) provides streaming SHA-256
verification for OEIS integer sequences.  It eliminates disk I/O by
hashing generator output incrementally, enabling CI/CD validation of
sequence generators at any scale.
"""

__version__ = "1.0.0"

from .verifier import StreamingVerifier, VerificationResult
from .manifest import Manifest, VerificationTier, Bound, load_manifest, load_index
from .generator import SequenceGenerator, Bound, register_generator

# Import generators to trigger registration decorators
from . import generators as _generators  # noqa: F401
