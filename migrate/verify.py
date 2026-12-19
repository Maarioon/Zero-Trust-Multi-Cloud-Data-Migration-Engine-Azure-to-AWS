"""Integrity verification via SHA-256 manifests."""
from __future__ import annotations

import hashlib


def sha256_stream(chunks) -> str:
    h = hashlib.sha256()
    for c in chunks:
        h.update(c)
    return h.hexdigest()


def reconcile(source: dict[str, str], dest: dict[str, str]) -> dict:
    missing = sorted(source.keys() - dest.keys())
    extra = sorted(dest.keys() - source.keys())
    corrupt = sorted(k for k in source.keys() & dest.keys() if source[k] != dest[k])
    return {"missing": missing, "extra": extra, "corrupt": corrupt, "safe_to_decommission": not (missing or corrupt)}
