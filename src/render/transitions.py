from __future__ import annotations

from typing import Any


TRANSITIONS = {"none", "hard_cut", "fade", "crossfade", "dip_to_black", "quick_zoom", "glitch_light"}


def _effects() -> Any:
    try:
        from moviepy import vfx
    except ImportError:
        from moviepy.editor import vfx
    return vfx


def _fade_in(clip: Any, duration: float) -> Any:
    if hasattr(clip, "with_effects"):
        return clip.with_effects([_effects().FadeIn(duration)])
    return clip.fadein(duration)


def _fade_out(clip: Any, duration: float) -> Any:
    if hasattr(clip, "with_effects"):
        return clip.with_effects([_effects().FadeOut(duration)])
    return clip.fadeout(duration)


def _resize(clip: Any, value: Any) -> Any:
    return clip.resized(value) if hasattr(clip, "resized") else clip.resize(value)


def _position(clip: Any, value: Any) -> Any:
    return clip.with_position(value) if hasattr(clip, "with_position") else clip.set_position(value)


def apply_transitions(clip: Any, transition_in: str, transition_out: str, transition_duration: float, frame_size: tuple[int, int], composite_type: Any) -> Any:
    transition_in = transition_in if transition_in in TRANSITIONS else "hard_cut"
    transition_out = transition_out if transition_out in TRANSITIONS else "hard_cut"
    duration = min(max(0.0, transition_duration), max(0.0, float(clip.duration) / 3))
    if transition_in in {"fade", "crossfade", "dip_to_black"}:
        clip = _fade_in(clip, duration * (1.25 if transition_in == "dip_to_black" else 1.0))
    if transition_out in {"fade", "crossfade", "dip_to_black"}:
        clip = _fade_out(clip, duration * (1.25 if transition_out == "dip_to_black" else 1.0))
    if transition_in in {"quick_zoom", "glitch_light"} or transition_out in {"quick_zoom", "glitch_light"}:
        clip_duration = float(clip.duration)
        strength = 0.045 if "glitch_light" in {transition_in, transition_out} else 0.08
        def zoom(t: float) -> float:
            scale = 1.0
            if transition_in in {"quick_zoom", "glitch_light"}:
                scale += strength * (1.0 - min(1.0, t / max(duration, 0.001)))
            if transition_out in {"quick_zoom", "glitch_light"}:
                scale += strength * min(1.0, max(0.0, (t - (clip_duration - duration)) / max(duration, 0.001)))
            return scale
        zoomed = _position(_resize(clip, zoom), "center")
        clip = composite_type([zoomed], size=frame_size)
        clip = clip.with_duration(zoomed.duration) if hasattr(clip, "with_duration") else clip.set_duration(zoomed.duration)
    return clip
