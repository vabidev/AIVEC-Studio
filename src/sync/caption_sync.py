from __future__ import annotations

from typing import Any


def split_short_chunks(text: str, max_words: int) -> list[str]:
    words = text.split()
    if not words:
        return []
    max_words = max(2, int(max_words))
    return [" ".join(words[index : index + max_words]) for index in range(0, len(words), max_words)]


def captions_for_segment(
    segment: dict[str, Any],
    start: float,
    end: float,
    mode: str,
    max_words: int,
) -> list[dict[str, Any]]:
    text = str(segment.get("caption") or segment.get("text") or "").strip()
    base = {
        "segment_id": str(segment.get("id", "")),
        "scene_id": str(segment.get("scene_id", "")),
    }
    if not text:
        return []
    if mode != "short_chunks":
        return [{**base, "start": round(start, 3), "end": round(end, 3), "text": text}]
    chunks = split_short_chunks(text, max_words)
    if len(chunks) <= 1:
        return [{**base, "start": round(start, 3), "end": round(end, 3), "text": text}]
    total_words = sum(len(chunk.split()) for chunk in chunks)
    cursor = start
    entries: list[dict[str, Any]] = []
    for index, chunk in enumerate(chunks):
        ratio = len(chunk.split()) / total_words
        chunk_end = end if index == len(chunks) - 1 else cursor + (end - start) * ratio
        entries.append(
            {**base, "start": round(cursor, 3), "end": round(chunk_end, 3), "text": chunk}
        )
        cursor = chunk_end
    return entries

