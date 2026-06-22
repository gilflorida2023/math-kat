"""OEIS API client for fetching sequence metadata."""

import gzip
import json
import re
from pathlib import Path
from typing import Optional
from urllib.request import urlopen
from urllib.error import HTTPError

OEIS_BASE = "https://oeis.org"
STRIPPED_URL = f"{OEIS_BASE}/stripped.gz"
NAMES_URL = f"{OEIS_BASE}/names.gz"

_A_NUM_RE = re.compile(r"\[A(\d{6})\]")


def fetch_sequence_json(oeis_id: str) -> Optional[dict]:
    """Fetch single sequence via OEIS JSON API.

    Returns the results entry dict, or None on failure.
    """
    url = f"{OEIS_BASE}/search?q=id:{oeis_id}&fmt=json"
    try:
        with urlopen(url, timeout=30) as resp:
            data = json.loads(resp.read().decode())
        if data.get("count", 0) > 0 and data.get("results"):
            return data["results"][0]
    except (HTTPError, OSError, json.JSONDecodeError):
        pass
    return None


def fetch_bfile(oeis_id: str, cache_dir: Optional[Path] = None) -> Optional[list[tuple[int, int]]]:
    """Download and parse an OEIS b-file.

    Returns list of (index, value) pairs.
    """
    anum = oeis_id.lstrip("A")
    url = f"{OEIS_BASE}/A{anum}/b{anum}.txt"

    if cache_dir:
        cache_path = cache_dir / f"{oeis_id}.bfile"
        if cache_path.exists():
            lines = cache_path.read_text().splitlines()
        else:
            try:
                with urlopen(url, timeout=30) as resp:
                    lines = resp.read().decode().splitlines()
                cache_path.write_text("\n".join(lines))
            except (HTTPError, OSError):
                return None
    else:
        try:
            with urlopen(url, timeout=30) as resp:
                lines = resp.read().decode().splitlines()
        except (HTTPError, OSError):
            return None

    entries = []
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) >= 2:
            try:
                idx = int(parts[0])
                val = int(parts[1])
                entries.append((idx, val))
            except ValueError:
                continue
    return entries


def download_stripped(dest: Path) -> dict[str, list[int]]:
    """Download and parse stripped.gz.

    Returns dict: A-number -> list of terms.
    """
    if dest.exists():
        data = dest.read_bytes()
    else:
        with urlopen(STRIPPED_URL, timeout=120) as resp:
            data = resp.read()
        dest.write_bytes(data)

    text = gzip.decompress(data).decode()
    sequences = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = _A_NUM_RE.match(line)
        if not m:
            continue
        anum = "A" + m.group(1)
        rest = line[m.end():].strip()
        if not rest:
            continue
        # Terms are comma-separated
        try:
            terms = [int(x) for x in rest.split(",")]
            sequences[anum] = terms
        except ValueError:
            continue
    return sequences


def download_names(dest: Path) -> dict[str, str]:
    """Download and parse names.gz.

    Returns dict: A-number -> sequence name.
    """
    if dest.exists():
        data = dest.read_bytes()
    else:
        with urlopen(NAMES_URL, timeout=120) as resp:
            data = resp.read()
        dest.write_bytes(data)

    text = gzip.decompress(data).decode()
    names = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = _A_NUM_RE.match(line)
        if not m:
            continue
        anum = "A" + m.group(1)
        rest = line[m.end():].strip().lstrip()
        names[anum] = rest
    return names
