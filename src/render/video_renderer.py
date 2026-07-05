from __future__ import annotations

import math
from typing import Any


def _resize(clip: Any, value: Any) -> Any:
    return clip.resized(value) if hasattr(clip, "resized") else clip.resize(value)


def _crop(clip: Any, **kwargs: Any) -> Any:
    return clip.cropped(**kwargs) if hasattr(clip, "cropped") else clip.crop(**kwargs)


def _subclip(clip: Any, start: float, end: float) -> Any:
    return clip.subclipped(start, end) if hasattr(clip, "subclipped") else clip.subclip(start, end)


def fit_video(clip: Any, size: tuple[int, int]) -> Any:
    width, height = size
    scale = max(width / float(clip.w), height / float(clip.h))
    clip = _resize(clip, scale)
    return _crop(clip, x_center=clip.w / 2, y_center=clip.h / 2, width=width, height=height)


def loop_video(clip: Any, duration: float, concatenate: Any) -> Any:
    if clip.duration <= 0:
        raise ValueError("Vídeo visual tem duração zero.")
    if clip.duration >= duration:
        return _subclip(clip, 0, duration)
    repetitions = max(1, math.ceil(duration / clip.duration))
    return _subclip(concatenate([clip] * repetitions, method="compose"), 0, duration)
