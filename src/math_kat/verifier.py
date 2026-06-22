"""Streaming SHA-256 verifier for integer sequences."""

import hashlib
import sys
from dataclasses import dataclass, field
from typing import Callable, Generator, Optional


@dataclass
class VerificationResult:
    matched: bool
    computed_hash: str
    expected_hash: str
    terms_processed: int
    checkpoints: dict[int, str]


def ascii_integer_lf(term: int, index: int = 0) -> bytes:
    return f"{term}\n".encode("ascii")


def bfile_index_value_lf(term: int, index: int = 0) -> bytes:
    return f"{index} {term}\n".encode("ascii")


class StreamingVerifier:
    """Incremental SHA-256 verifier for integer sequences.

    Accepts terms one at a time or from a generator, formats them
    according to the configured formatter, and accumulates a SHA-256
    hash.  Optional checkpoint hashes at regular intervals enable
    debugging of failures in large runs.

    Args:
        expected_hash: Expected SHA-256 hex digest (lowercase).
        formatter: Callable(int) -> bytes for formatting each term.
        buffer_size: Bytes to buffer before updating the hash.
        checkpoint_interval: Emit checkpoint hash every N terms.
    """

    def __init__(
        self,
        expected_hash: Optional[str] = None,
        formatter: Callable[[int, int], bytes] = ascii_integer_lf,
        buffer_size: int = 65536,
        checkpoint_interval: int = 0,
    ):
        self._expected = expected_hash.lower() if expected_hash else ""
        self._formatter = formatter
        self._buffer_size = buffer_size
        self._checkpoint_interval = checkpoint_interval
        self._sha256 = hashlib.sha256()
        self._buf = bytearray()
        self._count = 0
        self._checkpoints: dict[int, str] = {}

    def feed(self, term: int, index: int | None = None) -> None:
        if index is None:
            index = self._count + 1
        self._buf.extend(self._formatter(term, index))
        self._count += 1
        if len(self._buf) >= self._buffer_size:
            self._sha256.update(self._buf)
            self._buf.clear()
        if self._checkpoint_interval and self._count % self._checkpoint_interval == 0:
            h = self._sha256.copy()
            if self._buf:
                h.update(self._buf)
            self._checkpoints[self._count] = h.hexdigest()

    def feed_stream(self, stream: Generator[int, None, None]) -> VerificationResult:
        for term in stream:
            self.feed(term)
        return self.finalize()

    def finalize(self) -> VerificationResult:
        if self._buf:
            self._sha256.update(self._buf)
            self._buf.clear()
        computed = self._sha256.hexdigest()
        return VerificationResult(
            matched=(computed == self._expected),
            computed_hash=computed,
            expected_hash=self._expected,
            terms_processed=self._count,
            checkpoints=self._checkpoints,
        )

    @property
    def count(self) -> int:
        return self._count
