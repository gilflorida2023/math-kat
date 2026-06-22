"""Generator ABC and registry for Math-KAT."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Generator, Optional


@dataclass
class Bound:
    type: str  # "upper_limit" or "count"
    value: int

    def to_dict(self) -> dict:
        return {"type": self.type, "value": self.value}

    @classmethod
    def from_dict(cls, d: dict) -> "Bound":
        return cls(type=d.get("type", "count"), value=d["value"])

    @classmethod
    def from_tier_json(cls, d: dict) -> "Bound":
        return cls(type=d.get("type", "count"), value=d["value"])

    @classmethod
    def upper_limit(cls, n: int) -> "Bound":
        return cls(type="upper_limit", value=n)

    @classmethod
    def count(cls, n: int) -> "Bound":
        return cls(type="count", value=n)


class SequenceGenerator(ABC):
    """Abstract base for sequence generators.

    Each subclass implements `generate()` which yields terms
    (and optionally indices) up to the given bound.
    """

    @property
    @abstractmethod
    def oeis_id(self) -> str: ...

    @property
    @abstractmethod
    def name(self) -> str: ...

    @property
    def offset(self) -> int:
        return 1

    @property
    def formatting_spec(self) -> str:
        return "ascii_integer_lf"

    @abstractmethod
    def generate(self, bound: Bound) -> Generator[int, None, None]:
        """Yield terms up to the given bound."""


_REGISTRY: dict[str, type[SequenceGenerator]] = {}


def register_generator(cls: type[SequenceGenerator]):
    _REGISTRY[cls.oeis_id] = cls
    return cls


def get_generator(oeis_id: str) -> Optional[SequenceGenerator]:
    cls = _REGISTRY.get(oeis_id)
    if not cls:
        return None
    return cls()


def list_sequences() -> list[tuple[str, str]]:
    return [(oid, cls.name) for oid, cls in sorted(_REGISTRY.items())]
