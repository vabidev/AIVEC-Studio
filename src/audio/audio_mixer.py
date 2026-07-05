from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from utils import ROOT, resolve_project_path


def _moviepy_audio() -> tuple[Any, Any, Any]:
    try:
        from moviepy import AudioFileClip, CompositeAudioClip, concatenate_audioclips
    except ImportError:
        from moviepy.editor import AudioFileClip, CompositeAudioClip, concatenate_audioclips
    return AudioFileClip, CompositeAudioClip, concatenate_audioclips


def _start(clip: Any, value: float) -> Any:
    return clip.with_start(value) if hasattr(clip, "with_start") else clip.set_start(value)


def _duration(clip: Any, value: float) -> Any:
    return clip.with_duration(value) if hasattr(clip, "with_duration") else clip.set_duration(value)


def _audio(clip: Any, value: Any) -> Any:
    return clip.with_audio(value) if hasattr(clip, "with_audio") else clip.set_audio(value)


def _volume(clip: Any, value: float) -> Any:
    return clip.with_volume_scaled(value) if hasattr(clip, "with_volume_scaled") else clip.volumex(value)


def _subclip(clip: Any, start: float, end: float) -> Any:
    return clip.subclipped(start, end) if hasattr(clip, "subclipped") else clip.subclip(start, end)


def mix_scene_audio(video_clip: Any, scene: dict[str, Any], style: dict[str, Any], root: Path = ROOT) -> Any:
    AudioFileClip, CompositeAudioClip, _ = _moviepy_audio()
    duration = float(video_clip.duration)
    audio_style = style.get("audio", {})
    tracks: list[Any] = []
    voice = str(scene.get("voice_audio", "")).strip()
    if voice:
        voice_path = resolve_project_path(voice, root)
        if voice_path.is_file():
            track = AudioFileClip(str(voice_path))
            if track.duration > duration:
                track = _subclip(track, 0, duration)
            tracks.append(_volume(track, float(audio_style.get("voice_volume", 1.0))))
    for item in scene.get("sfx", []):
        if not isinstance(item, dict):
            continue
        path = resolve_project_path(str(item.get("path", "")), root)
        start = max(0.0, float(item.get("at", 0)))
        if not path.is_file() or start >= duration:
            continue
        track = AudioFileClip(str(path))
        if track.duration > duration - start:
            track = _subclip(track, 0, duration - start)
        volume = float(audio_style.get("sfx_volume", 0.6)) * float(item.get("volume", 1.0))
        tracks.append(_start(_volume(track, volume), start))
    if not tracks:
        return video_clip
    return _audio(video_clip, _duration(CompositeAudioClip(tracks), duration))


def add_background_music(video_clip: Any, music_value: str, style: dict[str, Any], root: Path = ROOT, volume: float | None = None, loop: bool = True) -> Any:
    if not music_value:
        return video_clip
    path = resolve_project_path(music_value, root)
    if not path.is_file():
        return video_clip
    AudioFileClip, CompositeAudioClip, concatenate_audioclips = _moviepy_audio()
    music = AudioFileClip(str(path))
    if loop:
        repeats = max(1, math.ceil(float(video_clip.duration) / max(float(music.duration), 0.01)))
        music = concatenate_audioclips([music] * repeats)
    if music.duration > video_clip.duration:
        music = _subclip(music, 0, float(video_clip.duration))
    music = _volume(music, float(volume if volume is not None else style.get("audio", {}).get("music_volume", 0.18)))
    tracks = [music]
    if getattr(video_clip, "audio", None) is not None:
        tracks.insert(0, video_clip.audio)
    return _audio(video_clip, _duration(CompositeAudioClip(tracks), float(video_clip.duration)))
