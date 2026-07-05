from __future__ import annotations

import hashlib
from typing import Any


MOTIONS = {"none", "slow_zoom_in", "slow_zoom_out", "pan_left", "pan_right", "pan_up", "pan_down", "quick_zoom", "auto"}


def _resize(clip: Any, value: Any) -> Any:
    return clip.resized(value) if hasattr(clip, "resized") else clip.resize(value)


def _position(clip: Any, value: Any) -> Any:
    return clip.with_position(value) if hasattr(clip, "with_position") else clip.set_position(value)


def _duration(clip: Any, value: float) -> Any:
    return clip.with_duration(value) if hasattr(clip, "with_duration") else clip.set_duration(value)


def resolve_auto(seed: str) -> str:
    choices = ["slow_zoom_in", "pan_right", "none", "slow_zoom_out", "pan_up", "pan_left"]
    return choices[hashlib.sha1(seed.encode("utf-8")).digest()[0] % len(choices)]


def apply_motion(clip: Any, motion: str, frame_size: tuple[int, int], duration: float, composite_type: Any, seed: str = "visual", intensity: float = 1.0) -> Any:
    motion = motion if motion in MOTIONS else "none"
    if motion == "auto":
        motion = resolve_auto(seed)
    if motion == "none" or duration <= 0:
        return _duration(clip, duration)
    width, height = frame_size
    amount = 0.11 if motion == "quick_zoom" else min(0.14, max(0.025, 0.055 * max(0.4, intensity)))
    progress = lambda t: max(0.0, min(1.0, t / max(duration if motion != "quick_zoom" else min(duration, 0.6), 0.001)))
    if motion in {"slow_zoom_in", "slow_zoom_out", "quick_zoom"}:
        scale = (lambda t: 1.0 + amount * progress(t)) if motion != "slow_zoom_out" else (lambda t: 1.0 + amount * (1.0 - progress(t)))
        animated = _position(_resize(clip, scale), "center")
        return _duration(composite_type([animated], size=(width, height)), duration)
    overscan = _duration(_resize(clip, 1.0 + amount), duration)
    extra_x = max(0.0, float(getattr(overscan, "w", width)) - width)
    extra_y = max(0.0, float(getattr(overscan, "h", height)) - height)
    if motion == "pan_left":
        position = lambda t: (-extra_x * progress(t), -extra_y / 2)
    elif motion == "pan_right":
        position = lambda t: (-extra_x * (1.0 - progress(t)), -extra_y / 2)
    elif motion == "pan_up":
        position = lambda t: (-extra_x / 2, -extra_y * progress(t))
    else:
        position = lambda t: (-extra_x / 2, -extra_y * (1.0 - progress(t)))
    return _duration(composite_type([_position(overscan, position)], size=(width, height)), duration)
