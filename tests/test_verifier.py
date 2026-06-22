"""Tests for StreamingVerifier."""

import hashlib
import unittest

from math_kat.verifier import StreamingVerifier, ascii_integer_lf, bfile_index_value_lf


class TestVerifier(unittest.TestCase):
    def test_single_term(self):
        verifier = StreamingVerifier()
        verifier.feed(42)
        result = verifier.finalize()
        expected = hashlib.sha256(b"42\n").hexdigest()
        self.assertEqual(result.computed_hash, expected)
        self.assertEqual(result.terms_processed, 1)

    def test_multiple_terms(self):
        verifier = StreamingVerifier()
        for n in range(1, 6):
            verifier.feed(n)
        result = verifier.finalize()
        expected = hashlib.sha256(b"1\n2\n3\n4\n5\n").hexdigest()
        self.assertEqual(result.computed_hash, expected)
        self.assertEqual(result.terms_processed, 5)

    def test_feed_stream(self):
        def gen():
            yield 10
            yield 20
            yield 30

        verifier = StreamingVerifier()
        result = verifier.feed_stream(gen())
        expected = hashlib.sha256(b"10\n20\n30\n").hexdigest()
        self.assertEqual(result.computed_hash, expected)
        self.assertEqual(result.terms_processed, 3)

    def test_expected_match(self):
        expected = hashlib.sha256(b"1\n2\n3\n").hexdigest()
        verifier = StreamingVerifier(expected_hash=expected)
        for n in (1, 2, 3):
            verifier.feed(n)
        result = verifier.finalize()
        self.assertTrue(result.matched)

    def test_expected_mismatch(self):
        verifier = StreamingVerifier(expected_hash="0" * 64)
        for n in (1, 2, 3):
            verifier.feed(n)
        result = verifier.finalize()
        self.assertFalse(result.matched)

    def test_bfile_format(self):
        verifier = StreamingVerifier(formatter=bfile_index_value_lf)
        verifier.feed(1, index=1)
        verifier.feed(2, index=2)
        result = verifier.finalize()
        expected = hashlib.sha256(b"1 1\n2 2\n").hexdigest()
        self.assertEqual(result.computed_hash, expected)

    def test_checkpoints(self):
        verifier = StreamingVerifier(checkpoint_interval=2)
        for n in range(1, 7):
            verifier.feed(n)
        result = verifier.finalize()
        cp2 = hashlib.sha256(b"1\n2\n").hexdigest()
        if 2 in result.checkpoints:
            self.assertEqual(result.checkpoints[2], cp2)

    def test_empty(self):
        verifier = StreamingVerifier()
        result = verifier.finalize()
        expected = hashlib.sha256(b"").hexdigest()
        self.assertEqual(result.computed_hash, expected)
        self.assertEqual(result.terms_processed, 0)

    def test_no_trailing_newline(self):
        verifier = StreamingVerifier()
        verifier.feed(1)
        result = verifier.finalize()
        self.assertEqual(result.computed_hash, hashlib.sha256(b"1\n").hexdigest())


if __name__ == "__main__":
    unittest.main()
