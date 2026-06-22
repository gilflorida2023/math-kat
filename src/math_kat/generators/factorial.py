"""Factorial numbers: A000142.

Iterative multiplication to avoid recursion limits.
"""

from typing import Generator

from ..generator import Bound, SequenceGenerator, register_generator


@register_generator
class FactorialGenerator(SequenceGenerator):
    oeis_id = "A000142"
    name = "Factorial numbers"
    offset = 0  # 0! = 1

    def generate(self, bound: Bound) -> Generator[int, None, None]:
        if bound.type == "upper_limit":
            n = 0
            fact = 1
            while True:
                if fact > bound.value:
                    break
                yield fact
                n += 1
                fact *= n
        else:
            fact = 1
            for n in range(bound.value):
                yield fact
                fact *= (n + 1)
