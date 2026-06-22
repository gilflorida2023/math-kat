"""Tests for OEIS fetch utilities (mock-heavy, no live network)."""

import unittest
from unittest.mock import patch, MagicMock

from math_kat.oeis import fetch_sequence_json


class TestOEIS(unittest.TestCase):
    @patch("math_kat.oeis.urlopen")
    def test_fetch_sequence_json_success(self, mock_urlopen):
        mock_resp = MagicMock()
        mock_resp.read.return_value = (
            b'{"count":1,"results":[{"id":"A000040","name":"Primes"}]}'
        )
        mock_urlopen.return_value.__enter__.return_value = mock_resp

        result = fetch_sequence_json("A000040")
        self.assertIsNotNone(result)
        self.assertEqual(result["id"], "A000040")

    @patch("math_kat.oeis.urlopen")
    def test_fetch_sequence_json_empty(self, mock_urlopen):
        mock_resp = MagicMock()
        mock_resp.read.return_value = b'{"count":0,"results":[]}'
        mock_urlopen.return_value.__enter__.return_value = mock_resp

        result = fetch_sequence_json("A999999")
        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
