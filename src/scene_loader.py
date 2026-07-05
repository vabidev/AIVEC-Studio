"""Compatibility helpers for projects that imported the V1 scene loader."""

from pathlib import Path
from typing import Any

from planning.edit_plan_loader import load_narration_segments
from render.renderer import resolve_runtime_scenes
from utils import ROOT, load_json


def load_scenes(root: Path = ROOT) -> list[dict[str, Any]]:
    scenes, _, _, _ = resolve_runtime_scenes(root)
    return scenes


def load_settings(root: Path = ROOT) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    return (
        load_json(root / "project/config/video_settings.json"),
        load_json(root / "project/config/style_settings.json"),
        load_json(root / "project/config/tts_settings.json"),
    )


def load_segments(root: Path = ROOT) -> list[dict[str, Any]]:
    return load_narration_segments(root)


def duration_hint(scene: dict[str, Any], default: float = 5.0) -> float:
    value = scene.get("duration", default)
    if isinstance(value, (int, float)) and float(value) > 0:
        return float(value)
    narration = str(scene.get("narration", ""))
    return max(1.2, len(narration.split()) / 2.55) if narration else default
