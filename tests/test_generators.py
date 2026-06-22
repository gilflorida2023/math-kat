"""Tests for all 5 reference generators."""

import unittest

from math_kat.generators import (
    PrimeGenerator,
    FibonacciGenerator,
    CatalanGenerator,
    FactorialGenerator,
    TotientGenerator,
)
from math_kat.generator import Bound, get_generator, list_sequences


class TestGenerators(unittest.TestCase):
    def test_primes_first_10(self):
        gen = PrimeGenerator()
        terms = list(gen.generate(Bound(type="count", value=10)))
        self.assertEqual(terms, [2, 3, 5, 7, 11, 13, 17, 19, 23, 29])

    def test_primes_upper_limit(self):
        gen = PrimeGenerator()
        terms = list(gen.generate(Bound(type="upper_limit", value=20)))
        self.assertEqual(terms, [2, 3, 5, 7, 11, 13, 17, 19])

    def test_fibonacci_first_10(self):
        gen = FibonacciGenerator()
        terms = list(gen.generate(Bound(type="count", value=10)))
        self.assertEqual(terms, [0, 1, 1, 2, 3, 5, 8, 13, 21, 34])

    def test_fibonacci_upper_limit(self):
        gen = FibonacciGenerator()
        terms = list(gen.generate(Bound(type="upper_limit", value=50)))
        self.assertEqual(terms, [0, 1, 1, 2, 3, 5, 8, 13, 21, 34])

    def test_fibonacci_offset(self):
        gen = FibonacciGenerator()
        self.assertEqual(gen.offset, 0)

    def test_catalan_first_10(self):
        gen = CatalanGenerator()
        terms = list(gen.generate(Bound(type="count", value=10)))
        self.assertEqual(terms, [1, 1, 2, 5, 14, 42, 132, 429, 1430, 4862])

    def test_catalan_offset(self):
        gen = CatalanGenerator()
        self.assertEqual(gen.offset, 0)

    def test_factorial_first_10(self):
        gen = FactorialGenerator()
        terms = list(gen.generate(Bound(type="count", value=10)))
        self.assertEqual(terms, [1, 1, 2, 6, 24, 120, 720, 5040, 40320, 362880])

    def test_factorial_offset(self):
        gen = FactorialGenerator()
        self.assertEqual(gen.offset, 0)

    def test_totient_first_10(self):
        gen = TotientGenerator()
        terms = list(gen.generate(Bound(type="count", value=10)))
        self.assertEqual(terms, [1, 1, 2, 2, 4, 2, 6, 4, 6, 4])

    def test_totient_upper_limit(self):
        gen = TotientGenerator()
        terms = list(gen.generate(Bound(type="upper_limit", value=12)))
        self.assertEqual(terms, [1, 1, 2, 2, 4, 2, 6, 4, 6, 4, 10, 4])
        self.assertEqual(len(terms), 12)

    def test_registry(self):
        seqs = list_sequences()
        oids = [s[0] for s in seqs]
        self.assertIn("A000040", oids)
        self.assertIn("A000045", oids)
        self.assertIn("A000108", oids)
        self.assertIn("A000142", oids)
        self.assertIn("A000010", oids)

        gen = get_generator("A000040")
        self.assertIsNotNone(gen)
        self.assertEqual(gen.oeis_id, "A000040")

        gen = get_generator("B999999")
        self.assertIsNone(gen)


if __name__ == "__main__":
    unittest.main()
