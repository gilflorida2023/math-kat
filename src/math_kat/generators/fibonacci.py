"""Fibonacci numbers: A000045.

Iterative O(n) generation to avoid repeated log-time recomputation
of huge integers.
"""

from typing import Generator

from ..generator import Bound, SequenceGenerator, register_generator


def fib_pair(n: int) -> tuple[int, int]:
    """Return (F(n), F(n+1)) using fast doubling."""
    if n == 0:
        return (0, 1)
    a, b = fib_pair(n >> 1)
    c = a * ((b << 1) - a)
    d = a * a + b * b
    if n & 1:
        return (d, c + d)
    return (c, d)


@register_generator
class FibonacciGenerator(SequenceGenerator):
    oeis_id = "A000045"
    name = "Fibonacci numbers"
    offset = 0  # OEIS offset for A000045 is 0: F(0)=0, F(1)=1

    def generate(self, bound: Bound) -> Generator[int, None, None]:
        a, b = 0, 1
        if bound.type == "upper_limit":
            if a <= bound.value:
                yield a
                while b <= bound.value:
                    yield b
                    a, b = b, a + b
        else:
            count = bound.value
            if count >= 1:
                yield a
            if count >= 2:
                yield b
            for _ in range(2, count):
                a, b = b, a + b
                yield b
