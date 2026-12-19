"""Chunk planning and resumability."""
from __future__ import annotations


def plan(objects: dict[str, int], chunk_bytes: int = 64 * 1024 * 1024) -> list[tuple[str, int, int]]:
    chunks = []
    for name in sorted(objects):
        size = objects[name]
        off = 0
        while off < size or (size == 0 and off == 0):
            chunks.append((name, off, min(chunk_bytes, size - off)))
            off += chunk_bytes
            if size == 0:
                break
    return chunks


def remaining(chunks: list[tuple[str, int, int]], completed: set[tuple[str, int]]) -> list[tuple[str, int, int]]:
    return [c for c in chunks if (c[0], c[1]) not in completed]
