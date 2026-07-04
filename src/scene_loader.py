from __future__ import annotations

from pathlib import Path
from typing import Any

from utils import AivecError, ROOT, load_json


SCENES_PATH = Path("project/roteiro/scenes.json")


def load_scenes(root: Path = ROOT) -> list[dict[str, Any]]:
    scenes = load_json(root / SCENES_PATH)
    if not isinstance(scenes, list):
        raise AivecError("scenes.json deve conter uma lista de cenas.")
    return scenes


def load_settings(root: Path = ROOT) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    video = load_json(root / "project/config/video_settings.json")
    style = load_json(root / "project/config/style_settings.json")
    tts = load_json(root / "project/config/tts_settings.json")
    for name, value in (("video_settings", video), ("style_settings", style), ("tts_settings", tts)):
        if not isinstance(value, dict):
            raise AivecError(f"{name}.json deve conter um objeto JSON.")
    return video, style, tts


def load_segments(root: Path = ROOT) -> list[dict[str, Any]]:
    path = root / "project/roteiro/narration_segments.json"
    if not path.exists():
        return []
    segments = load_json(path)
    if not isinstance(segments, list):
        raise AivecError("narration_segments.json deve conter uma lista.")
    return segments


def duration_hint(scene: dict[str, Any], default: float = 5.0) -> float:
    duration = scene.get("duration", "auto")
    if isinstance(duration, (int, float)) and float(duration) > 0:
        return float(duration)
    text = str(scene.get("narration", "")).strip()
    if text:
        return max(1.2, len(text.split()) / 2.55)
    return float(default)

