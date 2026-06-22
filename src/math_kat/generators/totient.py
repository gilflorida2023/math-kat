"""Euler's totient function: A000010.

Linear sieve to compute φ(n) for all n up to limit.
"""

from typing import Generator

from ..generator import Bound, SequenceGenerator, register_generator


@register_generator
class TotientGenerator(SequenceGenerator):
    oeis_id = "A000010"
    name = "Euler's totient φ(n)"
    offset = 1  # φ(1) = 1

    def generate(self, bound: Bound) -> Generator[int, None, None]:
        if bound.type == "upper_limit":
            limit = bound.value
        else:
            limit = bound.value  # generate first N values of φ(n)

        phi = list(range(limit + 1))
        is_prime = [True] * (limit + 1)
        primes = []

        for i in range(2, limit + 1):
            if is_prime[i]:
                primes.append(i)
                phi[i] = i - 1
            for p in primes:
                if i * p > limit:
                    break
                is_prime[i * p] = False
                if i % p == 0:
                    phi[i * p] = phi[i] * p
                    break
                phi[i * p] = phi[i] * (p - 1)

        if bound.type == "upper_limit":
            for n in range(1, limit + 1):
                yield phi[n]
        else:
            for n in range(1, bound.value + 1):
                yield phi[n]
