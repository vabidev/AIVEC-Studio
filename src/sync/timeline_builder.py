from __future__ import annotations

import subprocess
import wave
from collections import defaultdict
from pathlib import Path
from typing import Any

from scene_loader import load_scenes, load_segments, load_settings
from subtitles import write_ass, write_srt
from utils import (
    AivecError,
    ROOT,
    find_executable,
    parse_resolution,
    project_relative,
    resolve_project_path,
    save_json,
)

from .audio_probe import probe_duration
from .caption_sync import captions_for_segment


def _concat_pcm_wav(items: list[tuple[Path, float]], output: Path, sample_rate: int) -> None:
    params: tuple[int, int, int] | None = None
    chunks: list[bytes] = []
    for path, pause in items:
        with wave.open(str(path), "rb") as source:
            current = (source.getnchannels(), source.getsampwidth(), source.getframerate())
            if params is None:
                params = current
            if current != params or source.getcomptype() != "NONE":
                raise AivecError("WAVs têm formatos diferentes; instale FFmpeg para normalizá-los.")
            chunks.append(source.readframes(source.getnframes()))
            pause_frames = round(pause * current[2])
            chunks.append(b"\x00" * pause_frames * current[0] * current[1])
    if params is None:
        params = (1, 2, sample_rate)
    output.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(output), "wb") as target:
        target.setnchannels(params[0])
        target.setsampwidth(params[1])
        target.setframerate(params[2])
        target.writeframes(b"".join(chunks))


def concatenate_audio(items: list[tuple[Path, float]], output: Path, sample_rate: int = 44100) -> Path:
    if not items:
        raise AivecError("Não há áudio para concatenar.")
    ffmpeg = find_executable("ffmpeg")
    if not ffmpeg:
        _concat_pcm_wav(items, output, sample_rate)
        return output

    command: list[str] = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error"]
    for path, _ in items:
        command.extend(["-i", str(path)])
    filters: list[str] = []
    labels: list[str] = []
    for index, (_, pause) in enumerate(items):
        filters.append(
            f"[{index}:a]aresample={sample_rate},aformat=sample_fmts=s16:channel_layouts=mono[a{index}]"
        )
        labels.append(f"[a{index}]")
        if pause > 0:
            filters.append(
                f"anullsrc=r={sample_rate}:cl=mono,atrim=duration={pause:.6f}[p{index}]"
            )
            labels.append(f"[p{index}]")
    filters.append("".join(labels) + f"concat=n={len(labels)}:v=0:a=1[out]")
    command.extend(
        ["-filter_complex", ";".join(filters), "-map", "[out]", "-c:a", "pcm_s16le", str(output)]
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise AivecError(f"FFmpeg falhou ao concatenar narração: {result.stderr.strip()}")
    return output


def build_timeline(root: Path = ROOT) -> tuple[list[dict[str, Any]], Path | None]:
    scenes = load_scenes(root)
    segments = load_segments(root)
    video, style, tts = load_settings(root)
    scene_map = {str(scene.get("id")): scene for scene in scenes}
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for segment in segments:
        scene_id = str(segment.get("scene_id", ""))
        if scene_id not in scene_map:
            raise AivecError(f"Segmento {segment.get('id')} referencia cena inexistente: {scene_id}")
        grouped[scene_id].append(segment)

    caption_mode = str(tts.get("caption_mode", "segment"))
    if caption_mode not in {"scene", "segment", "short_chunks"}:
        raise AivecError("caption_mode deve ser scene, segment ou short_chunks.")
    max_words = int(style.get("caption_style", {}).get("max_words_per_caption", 7))
    default_pause = int(tts.get("pause_between_segments_ms", 180))
    sample_rate = int(tts.get("sample_rate", 22050))
    timeline: list[dict[str, Any]] = []
    scene_audio_paths: list[tuple[Path, float]] = []
    global_cursor = 0.0

    for scene in scenes:
        scene_id = str(scene.get("id"))
        scene_segments = grouped.get(scene_id, [])
        scene_cursor = 0.0
        scene_entries: list[dict[str, Any]] = []
        audio_items: list[tuple[Path, float]] = []

        for segment in scene_segments:
            audio_value = str(segment.get("audio_path", "")).strip()
            if not audio_value:
                raise AivecError(
                    f"Segmento {segment.get('id')} não possui audio_path. Rode o comando tts primeiro."
                )
            audio_path = resolve_project_path(audio_value, root)
            duration = probe_duration(audio_path)
            pause = max(0.0, float(segment.get("pause_after_ms", default_pause)) / 1000.0)
            start = global_cursor + scene_cursor
            end = start + duration
            scene_entries.extend(captions_for_segment(segment, start, end, caption_mode, max_words))
            audio_items.append((audio_path, pause))
            scene_cursor += duration + pause

        if audio_items:
            scene_audio = root / "project/assets/generated_voice" / f"{scene_id}.wav"
            concatenate_audio(audio_items, scene_audio, sample_rate)
            scene["voice_audio"] = project_relative(scene_audio, root)
            scene_audio_paths.append((scene_audio, 0.0))
            measured_scene_duration = probe_duration(scene_audio)
            scene_cursor = max(scene_cursor, measured_scene_duration)
        elif scene.get("voice_audio"):
            audio_path = resolve_project_path(str(scene["voice_audio"]), root)
            scene_cursor = probe_duration(audio_path)
            scene_audio_paths.append((audio_path, 0.0))
            caption_text = str(scene.get("captions", {}).get("text") or scene.get("narration") or "")
            if caption_text:
                scene_entries = [
                    {
                        "segment_id": f"{scene_id}_caption",
                        "scene_id": scene_id,
                        "start": round(global_cursor, 3),
                        "end": round(global_cursor + scene_cursor, 3),
                        "text": caption_text,
                    }
                ]
        else:
            duration = scene.get("duration")
            if not isinstance(duration, (int, float)) or float(duration) <= 0:
                raise AivecError(f"Cena {scene_id} não possui segmentos, áudio ou duração manual.")
            scene_cursor = float(duration)

        if caption_mode == "scene" and scene_entries:
            text = str(scene.get("captions", {}).get("text") or scene.get("narration") or "").strip()
            if not text:
                text = " ".join(str(item.get("caption") or item.get("text") or "") for item in scene_segments)
            scene_entries = [
                {
                    "segment_id": f"{scene_id}_caption",
                    "scene_id": scene_id,
                    "start": round(global_cursor, 3),
                    "end": round(global_cursor + scene_cursor, 3),
                    "text": text.strip(),
                }
            ]
        timeline.extend(scene_entries)
        automatic_duration = scene.get("duration") == "auto" or scene.get("duration_source") == "auto"
        if automatic_duration:
            scene["duration"] = round(scene_cursor, 3)
            scene["duration_source"] = "auto"
        global_cursor += float(scene.get("duration", scene_cursor))

    scenes_path = root / "project/roteiro/scenes.json"
    timeline_path = root / "project/subtitles/captions_timeline.json"
    save_json(scenes_path, scenes)
    save_json(timeline_path, timeline)
    write_srt(timeline, root / "project/subtitles/final.srt")
    write_ass(
        timeline,
        root / "project/subtitles/final.ass",
        style.get("caption_style", {}),
        parse_resolution(video.get("resolution", "1920x1080")),
    )

    master: Path | None = None
    if scene_audio_paths:
        master = root / "project/assets/generated_voice/narration_master.wav"
        concatenate_audio(scene_audio_paths, master, sample_rate)
    return timeline, master
