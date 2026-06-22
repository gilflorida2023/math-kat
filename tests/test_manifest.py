"""Tests for Manifest model and I/O."""

import json
import tempfile
import unittest
from pathlib import Path

from math_kat.manifest import (
    Manifest,
    VerificationTier,
    Bound,
    default_manifest,
    load_index,
    write_index,
)


class TestManifest(unittest.TestCase):
    def test_manifest_roundtrip(self):
        tier = VerificationTier(
            tier="ci_smoke",
            bound=Bound(type="count", value=100),
            sha256="abc123",
            total_terms=100,
        )
        man = default_manifest("A000040", "Primes")
        man.verification_tiers.append(tier)

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            path = f.name
            json.dump(man.to_dict(), f, indent=2)

        loaded = Manifest.load(path)
        self.assertEqual(loaded.oeis_id, "A000040")
        self.assertEqual(len(loaded.verification_tiers), 1)
        self.assertEqual(loaded.verification_tiers[0].sha256, "abc123")
        self.assertEqual(loaded.verification_tiers[0].bound.value, 100)

        Path(path).unlink()

    def test_default_manifest(self):
        man = default_manifest("A000045", "Fibonacci numbers")
        self.assertEqual(man.manifest_version, "1.0")
        self.assertEqual(man.oeis_id, "A000045")
        self.assertEqual(man.sequence_name, "Fibonacci numbers")
        self.assertIsNotNone(man.generation)
        self.assertEqual(man.generation.get("tool"), "math-kat")

    def test_bound_types(self):
        b1 = Bound(type="count", value=1000)
        self.assertEqual(b1.to_dict(), {"type": "count", "value": 1000})

        b2 = Bound(type="upper_limit", value=1000000)
        self.assertEqual(b2.to_dict(), {"type": "upper_limit", "value": 1000000})

    def test_checkpoint_hashes(self):
        man = default_manifest("A000108", "Catalan")
        man.checkpoint_hashes = {100: "abc", 200: "def"}
        d = man.to_dict()
        self.assertIn("checkpoint_hashes", d)
        self.assertEqual(d["checkpoint_hashes"]["100"], "abc")

        loaded = Manifest.from_dict(d)
        self.assertEqual(loaded.checkpoint_hashes[100], "abc")
        self.assertEqual(loaded.checkpoint_hashes[200], "def")

    def test_save_load(self, tmp_path=None):
        if tmp_path is None:
            import tempfile
            tmp_path = Path(tempfile.mkdtemp())
        man = default_manifest("A000142", "Factorials")
        man.verification_tiers.append(
            VerificationTier("ci_smoke", Bound("count", 10), "xyz789", 10)
        )
        path = tmp_path / "A000142.json"
        man.save(path)

        loaded = Manifest.load(path)
        self.assertEqual(loaded.oeis_id, "A000142")
        self.assertEqual(loaded.verification_tiers[0].sha256, "xyz789")


class TestIndex(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_index(self):
        man1 = default_manifest("A000040", "Primes")
        man1.verification_tiers.append(
            VerificationTier("ci_smoke", Bound("count", 100), "abc", 100)
        )
        man1.save(self.tmp / "A000040.json")

        man2 = default_manifest("A000045", "Fibonacci")
        man2.verification_tiers.append(
            VerificationTier("dev", Bound("upper_limit", 10000), "def", 20)
        )
        man2.save(self.tmp / "A000045.json")

        write_index(self.tmp)
        index = load_index(self.tmp)
        self.assertEqual(len(index), 2)


if __name__ == "__main__":
    import tempfile
    from math_kat.manifest import Manifest, VerificationTier, Bound, default_manifest
    unittest.main()
