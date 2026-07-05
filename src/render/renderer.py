from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np

from audio.audio_mixer import add_background_music, mix_scene_audio
from captions import caption_position, text_image
from ingest.manifest_builder import manifest_assets
from planning.edit_plan_loader import asset_index, load_edit_plan, load_manifest, load_narration_segments
from utils import AivecError, ROOT, load_json, parse_resolution, resolve_project_path

from .image_renderer import fit_image, hex_color, placeholder_image
from .motion import apply_motion
from .overlays import overlay_clip
from .transitions import apply_transitions
from .video_renderer import fit_video, loop_video


def _moviepy() -> dict[str, Any]:
    try:
        from moviepy import ColorClip, CompositeVideoClip, ImageClip, VideoFileClip, concatenate_videoclips
    except ImportError:
        try:
            from moviepy.editor import ColorClip, CompositeVideoClip, ImageClip, VideoFileClip, concatenate_videoclips
        except ImportError as exc:
            raise AivecError("MoviePy não está instalado. Rode: pip install -r requirements.txt") from exc
    return locals()


def _duration(clip: Any, value: float) -> Any:
    return clip.with_duration(value) if hasattr(clip, "with_duration") else clip.set_duration(value)


def _start(clip: Any, value: float) -> Any:
    return clip.with_start(value) if hasattr(clip, "with_start") else clip.set_start(value)


def _position(clip: Any, value: Any) -> Any:
    return clip.with_position(value) if hasattr(clip, "with_position") else clip.set_position(value)


def _subclip(clip: Any, start: float, end: float) -> Any:
    return clip.subclipped(start, end) if hasattr(clip, "subclipped") else clip.subclip(start, end)


def _without_audio(clip: Any) -> Any:
    return clip.without_audio() if hasattr(clip, "without_audio") else clip.set_audio(None)


def _candidate_valid(asset: dict[str, Any], root: Path) -> bool:
    return (
        asset.get("type") in {"image", "video"}
        and asset.get("safe_to_use", True) is not False
        and resolve_project_path(str(asset.get("path", "")), root).is_file()
    )


def _choose_visual(visual: dict[str, Any], assets: list[dict[str, Any]], index: dict[str, dict[str, Any]], used: Counter[str], root: Path) -> dict[str, Any] | None:
    mode = str(visual.get("mode", ""))
    candidates: list[dict[str, Any]] = []
    if mode == "asset_id":
        direct = index.get(str(visual.get("asset_id", "")))
        if direct and _candidate_valid(direct, root):
            candidates = [direct]
        elif visual.get("fallback_role"):
            candidates = [item for item in assets if item.get("role") == visual.get("fallback_role") and _candidate_valid(item, root)]
    elif mode == "by_tag":
        tags = set(str(tag) for tag in visual.get("tags", []))
        candidates = [item for item in assets if tags & set(item.get("tags", [])) and _candidate_valid(item, root)]
        candidates.sort(key=lambda item: (-len(tags & set(item.get("tags", []))), used[str(item.get("id"))], str(item.get("id"))))
        if not candidates and visual.get("fallback_role"):
            candidates = [item for item in assets if item.get("role") == visual.get("fallback_role") and _candidate_valid(item, root)]
    elif mode == "by_role":
        candidates = [item for item in assets if item.get("role") == visual.get("role") and _candidate_valid(item, root)]
    if not candidates:
        return None
    if mode != "by_tag" or not set(str(tag) for tag in visual.get("tags", [])) & set(candidates[0].get("tags", [])):
        candidates.sort(key=lambda item: (used[str(item.get("id"))], str(item.get("id"))))
    chosen = candidates[0]
    used[str(chosen.get("id"))] += 1
    return chosen


def resolve_runtime_scenes(root: Path = ROOT) -> tuple[list[dict[str, Any]], list[str], dict[str, Any], dict[str, Any]]:
    plan = load_edit_plan(root)
    manifest = load_manifest(root)
    assets = manifest_assets(manifest)
    index = asset_index(manifest)
    segments = load_narration_segments(root)
    segment_index = {str(item.get("id")): item for item in segments if item.get("id")}
    timeline = load_json(root / "project/generated/timeline.json", {})
    timeline_index = {str(item.get("id")): item for item in timeline.get("scenes", []) if isinstance(item, dict)} if isinstance(timeline, dict) else {}
    used: Counter[str] = Counter()
    warnings: list[str] = []
    runtime: list[dict[str, Any]] = []
    for source in plan.get("scenes", []):
        scene = dict(source)
        scene_id = str(scene.get("id", ""))
        narration_segments = [segment_index.get(str(value)) for value in scene.get("narration_segment_ids", [])]
        narration_segments = [item for item in narration_segments if item]
        narration = " ".join(str(item.get("text", "")).strip() for item in narration_segments).strip()
        selected = _choose_visual(scene.get("visual", {}), assets, index, used, root)
        if selected:
            visuals = [{
                "type": selected["type"],
                "path": selected["path"],
                "fit": "cover",
                "motion": scene.get("motion", "none"),
                "asset_id": selected["id"],
            }]
        else:
            selector = scene.get("visual", {})
            label = "PLACEHOLDER"
            if selector.get("mode") == "by_tag":
                label += ": " + ", ".join(str(item) for item in selector.get("tags", [])[:4])
            elif selector.get("role"):
                label += ": " + str(selector.get("role"))
            visuals = [{"type": "placeholder", "label": label, "motion": scene.get("motion", "none")}]
            warnings.append(f"{scene_id}: nenhum asset compatível; placeholder aplicado.")
        timeline_scene = timeline_index.get(scene_id, {})
        if timeline_scene.get("duration"):
            duration = float(timeline_scene["duration"])
        elif isinstance(scene.get("duration"), (int, float)):
            duration = float(scene["duration"])
        else:
            duration = max(1.2, len(narration.split()) / 2.55)
        overlays: list[dict[str, Any]] = []
        for item in scene.get("overlays", []):
            if not isinstance(item, dict):
                continue
            overlay = dict(item)
            if overlay.get("type") == "image" and overlay.get("asset_id"):
                asset = index.get(str(overlay["asset_id"]))
                if asset and asset.get("type") == "image":
                    overlay["path"] = asset.get("path", "")
            overlays.append(overlay)
        sfx_items: list[dict[str, Any]] = []
        for item in scene.get("sfx", []):
            if not isinstance(item, dict):
                continue
            effect = dict(item)
            asset = index.get(str(effect.get("asset_id", "")))
            if asset and asset.get("type") == "sfx":
                effect["path"] = asset.get("path", "")
                sfx_items.append(effect)
            else:
                warnings.append(f"{scene_id}: SFX {effect.get('asset_id', '')!r} ignorado.")
        caption = scene.get("caption", {}) if isinstance(scene.get("caption"), dict) else {}
        runtime.append({
            **scene,
            "duration": duration,
            "narration": narration,
            "voice_audio": str(timeline_scene.get("voice_audio", "")),
            "visuals": visuals,
            "overlays": overlays,
            "sfx": sfx_items,
            "captions": {
                "enabled": caption.get("mode", "from_segments") != "none",
                "style": caption.get("style", "default"),
                "text": " ".join(str(item.get("caption") or item.get("text") or "") for item in narration_segments),
            },
        })
    return runtime, warnings, plan, manifest


def _visual_clip(visual: dict[str, Any], duration: float, size: tuple[int, int], background: str, moviepy: dict[str, Any], root: Path, seed: str, intensity: float) -> Any:
    visual_type = str(visual.get("type", "placeholder"))
    if visual_type == "image":
        path = resolve_project_path(str(visual.get("path", "")), root)
        image = fit_image(path, size, str(visual.get("fit", "cover")), background)
        clip = moviepy["ImageClip"](np.asarray(image))
    elif visual_type == "video":
        path = resolve_project_path(str(visual.get("path", "")), root)
        source = fit_video(_without_audio(moviepy["VideoFileClip"](str(path))), size)
        clip = loop_video(source, duration, moviepy["concatenate_videoclips"])
    elif visual_type == "color":
        clip = moviepy["ColorClip"](size=size, color=hex_color(str(visual.get("color", background))))
    else:
        clip = moviepy["ImageClip"](np.asarray(placeholder_image(size, str(visual.get("label", "PLACEHOLDER")))))
    clip = _duration(clip, duration)
    return apply_motion(clip, str(visual.get("motion", "none")), size, duration, moviepy["CompositeVideoClip"], seed, intensity)


def _caption_layers(scene: dict[str, Any], scene_start: float, duration: float, timeline: list[dict[str, Any]], size: tuple[int, int], style: dict[str, Any], moviepy: dict[str, Any], root: Path) -> list[Any]:
    captions = scene.get("captions", {})
    if not captions.get("enabled", False):
        return []
    entries = [item for item in timeline if str(item.get("scene_id")) == str(scene.get("id"))]
    if not entries and captions.get("text"):
        entries = [{"start": scene_start, "end": scene_start + duration, "text": captions["text"]}]
    caption_style = dict(style.get("caption_style", {}))
    if captions.get("style") in {"impact", "impact_center"} and not scene.get("overlays"):
        caption_style["position"] = "center"
        caption_style["font_size"] = max(80, int(caption_style.get("font_size", 64)))
    band_height = max(140, round(size[1] * 0.3))
    layers: list[Any] = []
    for item in entries:
        local_start = max(0.0, float(item["start"]) - scene_start)
        local_end = min(duration, float(item["end"]) - scene_start)
        if local_end <= local_start:
            continue
        image = text_image(str(item["text"]), (size[0], band_height), caption_style, root)
        clip = moviepy["ImageClip"](np.asarray(image))
        clip = _position(clip, caption_position(str(caption_style.get("position", "bottom")), size, band_height))
        layers.append(_start(_duration(clip, local_end - local_start), local_start))
    return layers


def build_scene_clip(scene: dict[str, Any], scene_start: float, size: tuple[int, int], video: dict[str, Any], style: dict[str, Any], timeline: list[dict[str, Any]], moviepy: dict[str, Any], root: Path) -> Any:
    duration = float(scene.get("duration", video.get("default_image_duration", 5)))
    background = str(video.get("background_color", "#000000"))
    intensity = float(scene.get("editor_notes", {}).get("visual_intensity", 1)) + 1.0
    layers: list[Any] = [_duration(moviepy["ColorClip"](size=size, color=hex_color(background)), duration)]
    for index, visual in enumerate(scene.get("visuals", [])):
        layers.append(_visual_clip(visual, duration, size, background, moviepy, root, f"{scene.get('id')}:{index}", intensity))
    for overlay in scene.get("overlays", []):
        if not isinstance(overlay, dict):
            continue
        start = max(0.0, float(overlay.get("at", 0)))
        if start >= duration:
            continue
        overlay_duration = min(float(overlay.get("duration", duration - start)), duration - start)
        clip = overlay_clip(overlay, size, moviepy, root, style.get("caption_style", {}))
        if clip is not None:
            layers.append(_start(_duration(clip, overlay_duration), start))
    layers.extend(_caption_layers(scene, scene_start, duration, timeline, size, style, moviepy, root))
    scene_clip = _duration(moviepy["CompositeVideoClip"](layers, size=size), duration)
    scene_clip = mix_scene_audio(scene_clip, scene, style, root)
    return apply_transitions(scene_clip, str(scene.get("transition_in", "none")), str(scene.get("transition_out", "hard_cut")), float(video.get("transition_duration", 0.35)), size, moviepy["CompositeVideoClip"])


def render_video(root: Path = ROOT, preview: bool = False) -> Path:
    moviepy = _moviepy()
    scenes, warnings, plan, manifest = resolve_runtime_scenes(root)
    for warning in warnings:
        print(f"AVISO — {warning}")
    video = load_json(root / "project/config/video_settings.json")
    style = load_json(root / "project/config/style_settings.json")
    timeline = load_json(root / "project/generated/captions_timeline.json", [])
    if not isinstance(timeline, list):
        timeline = []
    render_settings = video.get("preview", {}) if preview else video
    size = parse_resolution(str(render_settings.get("resolution", video.get("resolution", "1920x1080"))))
    fps = int(render_settings.get("fps", video.get("fps", 30)))
    clips: list[Any] = []
    cursor = 0.0
    for scene in scenes:
        clip = build_scene_clip(scene, cursor, size, video, style, timeline, moviepy, root)
        clips.append(clip)
        cursor += float(clip.duration)
    if not clips:
        raise AivecError("Não há cenas para renderizar.")
    final = moviepy["concatenate_videoclips"](clips, method="compose")
    music = plan.get("music", {}) if isinstance(plan.get("music"), dict) else {}
    music_asset = asset_index(manifest).get(str(music.get("asset_id", "")))
    if music_asset and music_asset.get("type") == "music":
        final = add_background_music(final, str(music_asset.get("path", "")), style, root, float(music.get("volume", 0.16)), bool(music.get("loop", True)))
    if preview:
        max_duration = float(render_settings.get("max_duration", 30))
        if final.duration > max_duration:
            final = _subclip(final, 0, max_duration)
        output, preset = root / "project/output/preview.mp4", "ultrafast"
    else:
        output = root / "project/output" / str(video.get("output_filename", "final_video.mp4"))
        preset = "medium"
    output.parent.mkdir(parents=True, exist_ok=True)
    temp_audio = root / "project/output/logs/render_audio.m4a"
    try:
        final.write_videofile(str(output), fps=fps, codec="libx264", audio_codec="aac", preset=preset, threads=2, temp_audiofile=str(temp_audio), remove_temp=True, logger="bar")
    finally:
        try:
            final.close()
        except Exception:
            pass
    return output
