from __future__ import annotations

from typing import Any


TRANSITIONS = {"none", "hard_cut", "fade", "crossfade", "dip_to_black", "quick_zoom"}


def _effects_module() -> Any:
    try:
        from moviepy import vfx
    except ImportError:
        from moviepy.editor import vfx
    return vfx


def _fade_in(clip: Any, duration: float) -> Any:
    if duration <= 0:
        return clip
    if hasattr(clip, "with_effects"):
        return clip.with_effects([_effects_module().FadeIn(duration)])
    return clip.fadein(duration)


def _fade_out(clip: Any, duration: float) -> Any:
    if duration <= 0:
        return clip
    if hasattr(clip, "with_effects"):
        return clip.with_effects([_effects_module().FadeOut(duration)])
    return clip.fadeout(duration)


def _resize(clip: Any, value: Any) -> Any:
    if hasattr(clip, "resized"):
        return clip.resized(value)
    return clip.resize(value)


def _position(clip: Any, value: Any) -> Any:
    if hasattr(clip, "with_position"):
        return clip.with_position(value)
    return clip.set_position(value)


def apply_transitions(
    clip: Any,
    transition_in: str,
    transition_out: str,
    transition_duration: float,
    frame_size: tuple[int, int],
    composite_type: Any,
) -> Any:
    transition_in = transition_in if transition_in in TRANSITIONS else "hard_cut"
    transition_out = transition_out if transition_out in TRANSITIONS else "hard_cut"
    duration = min(max(0.0, transition_duration), max(0.0, float(clip.duration) / 3))

    # A rampa de opacidade fica dentro da duração da cena. Assim áudio e legendas
    # permanecem sincronizados, sem encurtar a timeline como um overlap faria.
    if transition_in in {"fade", "crossfade", "dip_to_black"}:
        clip = _fade_in(clip, duration if transition_in != "dip_to_black" else duration * 1.25)
    if transition_out in {"fade", "crossfade", "dip_to_black"}:
        clip = _fade_out(clip, duration if transition_out != "dip_to_black" else duration * 1.25)
    if transition_in == "quick_zoom" or transition_out == "quick_zoom":
        clip_duration = float(clip.duration)

        def zoom(t: float) -> float:
            scale = 1.0
            if transition_in == "quick_zoom":
                scale += 0.08 * (1.0 - min(1.0, t / max(duration, 0.001)))
            if transition_out == "quick_zoom":
                out_progress = max(0.0, (t - (clip_duration - duration)) / max(duration, 0.001))
                scale += 0.08 * min(1.0, out_progress)
            return scale

        zoomed = _resize(clip, zoom)
        zoomed = _position(zoomed, "center")
        clip = composite_type([zoomed], size=frame_size)
        if hasattr(clip, "with_duration"):
            clip = clip.with_duration(zoomed.duration)
        else:
            clip = clip.set_duration(zoomed.duration)
    return clip
