"""Prime number generator: A000040.

Delegates to fastsieve subprocess when available, otherwise falls
back to a simple sieve for small ranges.
"""

import shutil
import subprocess
from typing import Generator

from ..generator import Bound, SequenceGenerator, register_generator


_HAS_FASTSIEVE = shutil.which("fastsieve") is not None


@register_generator
class PrimeGenerator(SequenceGenerator):
    oeis_id = "A000040"
    name = "Prime numbers"
    offset = 1

    def generate(self, bound: Bound) -> Generator[int, None, None]:
        if bound.type == "count":
            target = bound.value
            limit = self._estimate_nth_prime(target)
        else:
            target = 0
            limit = bound.value

        if _HAS_FASTSIEVE:
            stream = self._via_fastsieve(limit)
        else:
            stream = self._simple_sieve(limit)

        if target:
            for i, p in enumerate(stream):
                if i >= target:
                    break
                yield p
        else:
            yield from stream

    def _via_fastsieve(self, limit: int) -> Generator[int, None, None]:
        proc = subprocess.Popen(
            ["fastsieve", "--limit", str(limit)],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
        )
        if proc.stdout is None:
            return
        for line in proc.stdout:
            line = line.strip()
            if line:
                yield int(line)
        proc.wait()

    def _simple_sieve(self, limit: int) -> Generator[int, None, None]:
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

    def _estimate_nth_prime(self, n: int) -> int:
        if n < 6:
            return [2, 3, 5, 7, 11, 13][n - 1]
        import math
        log_n = math.log(n)
        return int(n * (log_n + math.log(log_n)))
