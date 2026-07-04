from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageOps

from audio_mixer import add_background_music, mix_scene_audio
from captions import caption_position, text_image
from motion import apply_motion
from scene_loader import duration_hint, load_scenes, load_settings
from transitions import apply_transitions
from utils import AivecError, ROOT, load_json, parse_resolution, resolve_project_path


def _moviepy() -> dict[str, Any]:
    try:
        from moviepy import (
            ColorClip,
            CompositeVideoClip,
            ImageClip,
            VideoFileClip,
            concatenate_videoclips,
        )
    except ImportError:
        try:
            from moviepy.editor import (
                ColorClip,
                CompositeVideoClip,
                ImageClip,
                VideoFileClip,
                concatenate_videoclips,
            )
        except ImportError as exc:
            raise AivecError("MoviePy não está instalado. Rode: pip install -r requirements.txt") from exc
    return locals()


def _duration(clip: Any, value: float) -> Any:
    return clip.with_duration(value) if hasattr(clip, "with_duration") else clip.set_duration(value)


def _start(clip: Any, value: float) -> Any:
    return clip.with_start(value) if hasattr(clip, "with_start") else clip.set_start(value)


def _position(clip: Any, value: Any) -> Any:
    return clip.with_position(value) if hasattr(clip, "with_position") else clip.set_position(value)


def _resize(clip: Any, value: Any) -> Any:
    return clip.resized(value) if hasattr(clip, "resized") else clip.resize(value)


def _crop(clip: Any, **kwargs: Any) -> Any:
    return clip.cropped(**kwargs) if hasattr(clip, "cropped") else clip.crop(**kwargs)


def _subclip(clip: Any, start: float, end: float) -> Any:
    return clip.subclipped(start, end) if hasattr(clip, "subclipped") else clip.subclip(start, end)


def _without_audio(clip: Any) -> Any:
    return clip.without_audio() if hasattr(clip, "without_audio") else clip.set_audio(None)


def _hex_color(value: str) -> tuple[int, int, int]:
    try:
        color = ImageColor.getcolor(value, "RGB")
        return tuple(int(channel) for channel in color)
    except (ValueError, TypeError):
        return 0, 0, 0


def _fit_image(path: Path, size: tuple[int, int], fit: str, background: str) -> Image.Image:
    with Image.open(path) as opened:
        source = ImageOps.exif_transpose(opened).convert("RGB")
    if fit == "contain":
        contained = ImageOps.contain(source, size, Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", size, _hex_color(background))
        canvas.paste(contained, ((size[0] - contained.width) // 2, (size[1] - contained.height) // 2))
        return canvas
    return ImageOps.fit(source, size, Image.Resampling.LANCZOS, centering=(0.5, 0.5))


def _fit_video(clip: Any, size: tuple[int, int]) -> Any:
    width, height = size
    scale = max(width / float(clip.w), height / float(clip.h))
    clip = _resize(clip, scale)
    return _crop(clip, x_center=clip.w / 2, y_center=clip.h / 2, width=width, height=height)


def _loop_video(clip: Any, duration: float, concatenate: Any) -> Any:
    if clip.duration <= 0:
        raise AivecError("Vídeo visual tem duração zero.")
    if clip.duration >= duration:
        return _subclip(clip, 0, duration)
    repetitions = max(1, math.ceil(duration / clip.duration))
    return _subclip(concatenate([clip] * repetitions, method="compose"), 0, duration)


def _visual_clip(
    visual: dict[str, Any],
    duration: float,
    size: tuple[int, int],
    background: str,
    moviepy: dict[str, Any],
    root: Path,
    seed: str,
    intensity: float,
) -> Any:
    visual_type = str(visual.get("type", "image"))
    if visual_type == "image":
        path = resolve_project_path(str(visual.get("path", "")), root)
        if not path.is_file():
            raise AivecError(f"Imagem não encontrada: {path}")
        image = _fit_image(path, size, str(visual.get("fit", "cover")), background)
        clip = moviepy["ImageClip"](np.asarray(image))
    elif visual_type == "video":
        path = resolve_project_path(str(visual.get("path", "")), root)
        if not path.is_file():
            raise AivecError(f"Vídeo não encontrado: {path}")
        source = _without_audio(moviepy["VideoFileClip"](str(path)))
        source = _fit_video(source, size)
        clip = _loop_video(source, duration, moviepy["concatenate_videoclips"])
    elif visual_type == "text":
        color = _hex_color(str(visual.get("color", background)))
        clip = moviepy["ColorClip"](size=size, color=color)
        settings = {
            "font": visual.get("font", "Arial"),
            "font_size": visual.get("font_size", 82),
            "color": visual.get("text_color", "#FFFFFF"),
            "stroke_width": visual.get("stroke_width", 2),
            "stroke_color": visual.get("stroke_color", "#000000"),
            "max_width_percent": 0.85,
        }
        layer = moviepy["ImageClip"](np.asarray(text_image(str(visual.get("text", "")), size, settings, root)))
        layer = _duration(layer, duration)
        clip = moviepy["CompositeVideoClip"]([_duration(clip, duration), layer], size=size)
    else:
        color = _hex_color(str(visual.get("color", background)))
        clip = moviepy["ColorClip"](size=size, color=color)
    clip = _duration(clip, duration)
    return apply_motion(
        clip,
        str(visual.get("motion", "none")),
        size,
        duration,
        moviepy["CompositeVideoClip"],
        seed,
        intensity,
    )


def _visual_schedule(visuals: list[dict[str, Any]], scene_duration: float) -> list[tuple[dict[str, Any], float, float]]:
    if not visuals:
        return []
    explicit = any("at" in visual or "duration" in visual for visual in visuals)
    result: list[tuple[dict[str, Any], float, float]] = []
    if explicit:
        cursor = 0.0
        for visual in visuals:
            start = max(0.0, float(visual.get("at", cursor)))
            duration = max(0.04, float(visual.get("duration", scene_duration - start)))
            duration = min(duration, max(0.04, scene_duration - start))
            result.append((visual, start, duration))
            cursor = start + duration
    else:
        part = scene_duration / len(visuals)
        for index, visual in enumerate(visuals):
            start = index * part
            duration = scene_duration - start if index == len(visuals) - 1 else part
            result.append((visual, start, duration))
    return result


def _xy(position: str, frame: tuple[int, int], item: tuple[int, int]) -> tuple[int, int]:
    width, height = frame
    item_width, item_height = item
    margin_x, margin_y = round(width * 0.04), round(height * 0.05)
    mapping = {
        "top": ((width - item_width) // 2, margin_y),
        "bottom": ((width - item_width) // 2, height - item_height - margin_y),
        "left": (margin_x, (height - item_height) // 2),
        "right": (width - item_width - margin_x, (height - item_height) // 2),
        "top_left": (margin_x, margin_y),
        "top_right": (width - item_width - margin_x, margin_y),
        "bottom_left": (margin_x, height - item_height - margin_y),
        "bottom_right": (width - item_width - margin_x, height - item_height - margin_y),
    }
    return mapping.get(position, ((width - item_width) // 2, (height - item_height) // 2))


def _overlay_clip(
    overlay: dict[str, Any],
    size: tuple[int, int],
    moviepy: dict[str, Any],
    root: Path,
    default_style: dict[str, Any],
) -> Any | None:
    overlay_type = str(overlay.get("type", "text"))
    if overlay_type == "text":
        canvas_height = int(overlay.get("height", max(150, size[1] * 0.42)))
        settings = dict(default_style)
        settings.update({key: value for key, value in overlay.items() if key in settings or key.startswith("font")})
        settings["color"] = overlay.get("color", settings.get("color", "#FFFFFF"))
        settings["font_size"] = overlay.get("font_size", settings.get("font_size", 64))
        settings["highlight_keywords"] = bool(overlay.get("highlight_keywords", False))
        image = text_image(str(overlay.get("text", "")), (size[0], canvas_height), settings, root)
    elif overlay_type == "image":
        path = resolve_project_path(str(overlay.get("path", "")), root)
        if not path.is_file():
            return None
        with Image.open(path) as opened:
            image = ImageOps.exif_transpose(opened).convert("RGBA")
        target_width = int(overlay.get("width", image.width))
        target_height = int(overlay.get("height", round(image.height * target_width / image.width)))
        image = image.resize((target_width, target_height), Image.Resampling.LANCZOS)
    elif overlay_type in {"rectangle", "circle", "marker"}:
        item_width = int(overlay.get("width", size[0] * 0.42))
        item_height = int(overlay.get("height", size[1] * 0.18))
        image = Image.new("RGBA", (item_width, item_height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        color = ImageColor.getcolor(str(overlay.get("color", "#FFD400AA")), "RGBA")
        stroke = max(2, int(overlay.get("stroke_width", 6)))
        if overlay_type == "rectangle":
            draw.rounded_rectangle((stroke, stroke, item_width - stroke, item_height - stroke), radius=18, fill=color)
        else:
            draw.ellipse((stroke, stroke, item_width - stroke, item_height - stroke), outline=color, width=stroke)
    else:
        return None
    clip = moviepy["ImageClip"](np.asarray(image))
    clip = _position(clip, _xy(str(overlay.get("position", "center")), size, image.size))
    return clip


def _caption_layers(
    scene: dict[str, Any],
    scene_start: float,
    duration: float,
    timeline: list[dict[str, Any]],
    size: tuple[int, int],
    style: dict[str, Any],
    moviepy: dict[str, Any],
    root: Path,
) -> list[Any]:
    captions = scene.get("captions", {})
    if not captions.get("enabled", False):
        return []
    entries = [entry for entry in timeline if str(entry.get("scene_id")) == str(scene.get("id"))]
    if not entries:
        text = str(captions.get("text") or scene.get("narration") or "").strip()
        if text:
            entries = [{"start": scene_start, "end": scene_start + duration, "text": text}]
    layers = []
    caption_style = dict(style.get("caption_style", {}))
    if captions.get("style") == "impact_center":
        caption_style["position"] = "center"
        caption_style["font_size"] = max(80, int(caption_style.get("font_size", 64)))
    band_height = max(140, round(size[1] * 0.3))
    highlights = captions.get("highlight_words", [])
    for entry in entries:
        local_start = max(0.0, float(entry["start"]) - scene_start)
        local_end = min(duration, float(entry["end"]) - scene_start)
        if local_end <= local_start:
            continue
        image = text_image(str(entry["text"]), (size[0], band_height), caption_style, root, highlights)
        clip = moviepy["ImageClip"](np.asarray(image))
        position = caption_position(str(caption_style.get("position", "bottom")), size, band_height)
        clip = _position(clip, position)
        clip = _start(_duration(clip, local_end - local_start), local_start)
        layers.append(clip)
    return layers


def build_scene_clip(
    scene: dict[str, Any],
    scene_start: float,
    size: tuple[int, int],
    video: dict[str, Any],
    style: dict[str, Any],
    timeline: list[dict[str, Any]],
    moviepy: dict[str, Any],
    root: Path,
) -> Any:
    duration = duration_hint(scene, float(video.get("default_image_duration", 5)))
    background = str(video.get("background_color", "#000000"))
    intensity = float(scene.get("editor_notes", {}).get("visual_intensity", 1)) + 1.0
    layers: list[Any] = [
        _duration(moviepy["ColorClip"](size=size, color=_hex_color(background)), duration)
    ]
    for index, (visual, start, visual_duration) in enumerate(
        _visual_schedule(scene.get("visuals", []), duration)
    ):
        clip = _visual_clip(
            visual,
            visual_duration,
            size,
            background,
            moviepy,
            root,
            f"{scene.get('id')}:{index}",
            intensity,
        )
        layers.append(_start(clip, start))

    for overlay in scene.get("overlays", []):
        if not isinstance(overlay, dict):
            continue
        start = max(0.0, float(overlay.get("at", 0)))
        if start >= duration:
            continue
        overlay_duration = min(float(overlay.get("duration", duration - start)), duration - start)
        clip = _overlay_clip(overlay, size, moviepy, root, style.get("caption_style", {}))
        if clip is not None:
            layers.append(_start(_duration(clip, overlay_duration), start))

    layers.extend(_caption_layers(scene, scene_start, duration, timeline, size, style, moviepy, root))
    scene_clip = _duration(moviepy["CompositeVideoClip"](layers, size=size), duration)
    scene_clip = mix_scene_audio(scene_clip, scene, style, root)
    transition_in = str(scene.get("transition_in", "none"))
    transition_out = str(scene.get("transition_out", video.get("default_transition", "hard_cut")))
    return apply_transitions(
        scene_clip,
        transition_in,
        transition_out,
        float(video.get("transition_duration", 0.35)),
        size,
        moviepy["CompositeVideoClip"],
    )


def render_video(root: Path = ROOT, preview: bool = False) -> Path:
    moviepy = _moviepy()
    scenes = load_scenes(root)
    video, style, _ = load_settings(root)
    timeline_path = root / "project/subtitles/captions_timeline.json"
    timeline = load_json(timeline_path) if timeline_path.is_file() else []
    if not isinstance(timeline, list):
        timeline = []
    render_settings = video.get("preview", {}) if preview else video
    size = parse_resolution(str(render_settings.get("resolution", video.get("resolution"))))
    fps = int(render_settings.get("fps", video.get("fps", 30)))

    scene_clips = []
    cursor = 0.0
    previous_transition = ""
    for source_scene in scenes:
        scene = dict(source_scene)
        if (
            previous_transition == "crossfade"
            and str(scene.get("transition_in", "none")) in {"none", "hard_cut"}
        ):
            scene["transition_in"] = "crossfade"
        clip = build_scene_clip(scene, cursor, size, video, style, timeline, moviepy, root)
        scene_clips.append(clip)
        cursor += float(clip.duration)
        previous_transition = str(scene.get("transition_out", video.get("default_transition", "hard_cut")))
    if not scene_clips:
        raise AivecError("Não há cenas para renderizar.")
    final = moviepy["concatenate_videoclips"](scene_clips, method="compose")
    final = add_background_music(final, str(video.get("background_music", "")), style, root)
    if preview:
        max_duration = float(render_settings.get("max_duration", 30))
        if final.duration > max_duration:
            final = _subclip(final, 0, max_duration)
        output = root / "project/output/preview.mp4"
        preset = "ultrafast"
    else:
        output = root / "project/output" / str(video.get("output_filename", "final_video.mp4"))
        preset = "medium"
    output.parent.mkdir(parents=True, exist_ok=True)
    temp_audio = root / "project/output/logs/render_audio.m4a"
    try:
        final.write_videofile(
            str(output),
            fps=fps,
            codec="libx264",
            audio_codec="aac",
            preset=preset,
            threads=2,
            temp_audiofile=str(temp_audio),
            remove_temp=True,
            logger="bar",
        )
    finally:
        try:
            final.close()
        except Exception:
            pass
    return output
