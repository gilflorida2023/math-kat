"""Manifest models and I/O for Math-KAT verification tiers."""

import json
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional


@dataclass
class Bound:
    type: str  # "upper_limit" or "count"
    value: int

    def to_dict(self):
        return {"type": self.type, "value": self.value}

    @classmethod
    def from_dict(cls, d):
        return cls(type=d["type"], value=d["value"])


@dataclass
class VerificationTier:
    tier: str
    bound: Bound
    sha256: str
    total_terms: int

    def to_dict(self):
        return {
            "tier": self.tier,
            "bound": self.bound.to_dict(),
            "sha256": self.sha256,
            "total_terms": self.total_terms,
        }

    @classmethod
    def from_dict(cls, d):
        return cls(
            tier=d["tier"],
            bound=Bound.from_dict(d["bound"]),
            sha256=d["sha256"],
            total_terms=d["total_terms"],
        )


@dataclass
class Manifest:
    manifest_version: str
    oeis_id: str
    sequence_name: str
    formatting_spec: str
    offset: int
    verification_tiers: list[VerificationTier]
    checkpoint_hashes: dict[int, str] = field(default_factory=dict)
    generation: Optional[dict] = None
    oeis_metadata: Optional[dict] = None

    def to_dict(self):
        d = {
            "manifest_version": self.manifest_version,
            "oeis_id": self.oeis_id,
            "sequence_name": self.sequence_name,
            "formatting_spec": self.formatting_spec,
            "offset": self.offset,
            "verification_tiers": [t.to_dict() for t in self.verification_tiers],
        }
        if self.checkpoint_hashes:
            d["checkpoint_hashes"] = {
                str(k): v for k, v in self.checkpoint_hashes.items()
            }
        if self.generation:
            d["generation"] = self.generation
        if self.oeis_metadata:
            d["oeis_metadata"] = self.oeis_metadata
        return d

    def save(self, path: str | Path):
        with open(path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)
            f.write("\n")

    @classmethod
    def load(cls, path: str | Path) -> "Manifest":
        with open(path) as f:
            d = json.load(f)
        return cls.from_dict(d)

    @classmethod
    def from_dict(cls, d: dict) -> "Manifest":
        tiers = [VerificationTier.from_dict(t) for t in d["verification_tiers"]]
        checkpoints = {}
        if "checkpoint_hashes" in d:
            checkpoints = {int(k): v for k, v in d["checkpoint_hashes"].items()}
        return cls(
            manifest_version=d.get("manifest_version", "1.0"),
            oeis_id=d["oeis_id"],
            sequence_name=d["sequence_name"],
            formatting_spec=d.get("formatting_spec", "ascii_integer_lf"),
            offset=d.get("offset", 1),
            verification_tiers=tiers,
            checkpoint_hashes=checkpoints,
            generation=d.get("generation"),
            oeis_metadata=d.get("oeis_metadata"),
        )


def default_manifest(
    oeis_id: str,
    sequence_name: str,
    formatting_spec: str = "ascii_integer_lf",
    offset: int = 1,
) -> Manifest:
    return Manifest(
        manifest_version="1.0",
        oeis_id=oeis_id,
        sequence_name=sequence_name,
        formatting_spec=formatting_spec,
        offset=offset,
        verification_tiers=[],
        generation={
            "tool": "math-kat",
            "version": "1.0.0",
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        },
    )


def load_manifest(oeis_id: str, manifest_dir: str | Path = "manifests") -> Manifest:
    path = Path(manifest_dir) / f"{oeis_id}.json"
    return Manifest.load(path)


def load_index(manifest_dir: str | Path = "manifests") -> list[dict]:
    path = Path(manifest_dir) / "index.json"
    if path.exists():
        with open(path) as f:
            data = json.load(f)
        if data:
            return data
    # Build index from manifest files
    return _build_index(Path(manifest_dir))


def write_index(manifest_dir: str | Path = "manifests"):
    index = _build_index(Path(manifest_dir))
    path = Path(manifest_dir) / "index.json"
    with open(path, "w") as f:
        json.dump(index, f, indent=2)
        f.write("\n")


def _build_index(manifest_dir: Path) -> list[dict]:
    index = []
    for mf in sorted(manifest_dir.glob("A*.json")):
        if mf.name == "index.json":
            continue
        man = Manifest.load(mf)
        for tier in man.verification_tiers:
            index.append({
                "oeis_id": man.oeis_id,
                "sequence_name": man.sequence_name,
                "tier": tier.tier,
                "bound": tier.bound.to_dict(),
                "sha256": tier.sha256,
                "total_terms": tier.total_terms,
            })
    return index
