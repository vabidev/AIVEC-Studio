from __future__ import annotations

from pathlib import Path
from typing import Any

from audio.audio_probe import probe_duration
from audio.narration_builder import concatenate_audio
from planning.edit_plan_loader import load_edit_plan, load_narration_segments
from utils import AivecError, ROOT, load_json, parse_resolution, project_relative, resolve_project_path, save_json

from .subtitle_generator import write_ass, write_srt


def _estimated_duration(text: str) -> float:
    return max(0.8, len(text.split()) / 2.55)


def _find_segment_audio(segment: dict[str, Any], root: Path) -> Path | None:
    value = str(segment.get("audio_path", "")).strip()
    if value:
        path = resolve_project_path(value, root)
        return path if path.is_file() else None
    directory = root / "project/input/audio/narration"
    segment_id = str(segment.get("id", ""))
    for path in sorted(directory.rglob(f"{segment_id}.*")):
        if path.is_file() and path.suffix.casefold() in {".wav", ".mp3", ".m4a", ".aac", ".ogg", ".flac", ".opus"}:
            return path
    return None


def sync_project(root: Path = ROOT) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    plan = load_edit_plan(root)
    segments = load_narration_segments(root)
    if not segments:
        raise AivecError("narration_segments.json está vazio. Rode auto-plan primeiro.")
    segment_index = {str(item.get("id")): item for item in segments if item.get("id")}
    video = load_json(root / "project/config/video_settings.json")
    style = load_json(root / "project/config/style_settings.json")
    tts = load_json(root / "project/config/tts_settings.json")
    sample_rate = int(tts.get("sample_rate", 22050))
    default_pause = int(tts.get("pause_between_segments_ms", 180))
    entries: list[dict[str, Any]] = []
    timeline_scenes: list[dict[str, Any]] = []
    warnings: list[str] = []
    cursor = 0.0
    master_items: list[tuple[Path, float]] = []
    all_scenes_have_audio = True

    for scene in plan.get("scenes", []):
        scene_id = str(scene.get("id", ""))
        scene_start = cursor
        local_cursor = 0.0
        audio_items: list[tuple[Path, float]] = []
        every_segment_has_audio = True
        segment_ids = [str(value) for value in scene.get("narration_segment_ids", [])]
        for segment_id in segment_ids:
            segment = segment_index.get(segment_id)
            if not segment:
                raise AivecError(f"Cena {scene_id} referencia segmento inexistente: {segment_id}")
            text = str(segment.get("text", "")).strip()
            audio_path = _find_segment_audio(segment, root)
            if audio_path:
                duration = probe_duration(audio_path)
                segment["audio_path"] = project_relative(audio_path, root)
            else:
                duration = _estimated_duration(text)
                every_segment_has_audio = False
                warnings.append(f"{segment_id}: áudio ausente; duração estimada.")
            pause = max(0.0, float(segment.get("pause_after_ms", default_pause)) / 1000.0)
            start = scene_start + local_cursor
            end = start + duration
            entries.append(
                {
                    "segment_id": segment_id,
                    "scene_id": scene_id,
                    "start": round(start, 3),
                    "end": round(end, 3),
                    "text": str(segment.get("caption") or text),
                    "duration_source": "ffprobe" if audio_path else "estimate",
                }
            )
            if audio_path:
                audio_items.append((audio_path, pause))
            local_cursor += duration + pause
        if not segment_ids:
            duration_value = scene.get("duration", 4.0)
            local_cursor = float(duration_value) if isinstance(duration_value, (int, float)) else 4.0
            every_segment_has_audio = False
        compiled: Path | None = None
        if audio_items and every_segment_has_audio:
            compiled = root / "project/input/audio/narration/compiled" / f"{scene_id}.wav"
            concatenate_audio(audio_items, compiled, sample_rate)
            local_cursor = probe_duration(compiled)
            master_items.append((compiled, 0.0))
        else:
            all_scenes_have_audio = False
        local_cursor = max(0.04, local_cursor)
        timeline_scenes.append(
            {
                "id": scene_id,
                "start": round(scene_start, 3),
                "end": round(scene_start + local_cursor, 3),
                "duration": round(local_cursor, 3),
                "duration_source": "ffprobe" if compiled else "estimate",
                "voice_audio": project_relative(compiled, root) if compiled else "",
                "narration_segment_ids": segment_ids,
            }
        )
        cursor += local_cursor

    master: Path | None = None
    if master_items and all_scenes_have_audio:
        master = root / "project/input/audio/narration/narration_master.wav"
        concatenate_audio(master_items, master, sample_rate)
    timeline = {
        "schema_version": 2,
        "duration": round(cursor, 3),
        "duration_source": "ffprobe" if all_scenes_have_audio else "mixed",
        "narration_master": project_relative(master, root) if master else "",
        "scenes": timeline_scenes,
        "warnings": warnings,
    }
    generated = root / "project/generated"
    save_json(generated / "narration_segments.json", segments)
    save_json(generated / "captions_timeline.json", entries)
    save_json(generated / "timeline.json", timeline)
    write_srt(entries, generated / "final.srt")
    write_ass(entries, generated / "final.ass", style.get("caption_style", {}), parse_resolution(str(video.get("resolution", "1920x1080"))))
    return entries, timeline
