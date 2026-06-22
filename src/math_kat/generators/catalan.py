"""Catalan numbers: A000108.

Uses binomial coefficient: C_n = binom(2n, n) / (n + 1).
"""

from typing import Generator

from ..generator import Bound, SequenceGenerator, register_generator


def binomial(n: int, k: int) -> int:
    if k < 0 or k > n:
        return 0
    if k == 0 or k == n:
        return 1
    k = min(k, n - k)
    result = 1
    for i in range(1, k + 1):
        result = result * (n - k + i) // i
    return result


@register_generator
class CatalanGenerator(SequenceGenerator):
    oeis_id = "A000108"
    name = "Catalan numbers"
    offset = 0  # C_0 = 1

    def generate(self, bound: Bound) -> Generator[int, None, None]:
        if bound.type == "upper_limit":
            n = 0
            while True:
                cn = binomial(2 * n, n) // (n + 1)
                if cn > bound.value:
                    break
                yield cn
                n += 1
        else:
            for n in range(bound.value):
                yield binomial(2 * n, n) // (n + 1)
