"""Compatibility helpers for segment captions."""

from typing import Any


def captions_for_segment(segment: dict[str, Any], start: float, end: float, mode: str = "segment", max_words: int = 7) -> list[dict[str, Any]]:
    text = str(segment.get("caption") or segment.get("text") or "").strip()
    return [{
        "segment_id": str(segment.get("id", "")),
        "scene_id": str(segment.get("scene_id", "")),
        "start": round(start, 3),
        "end": round(end, 3),
        "text": text,
    }] if text else []
