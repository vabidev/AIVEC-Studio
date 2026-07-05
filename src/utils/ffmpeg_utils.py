from __future__ import annotations

import json
import shutil
import subprocess
import wave
from pathlib import Path
from typing import Any


def find_executable(name_or_path: str) -> str | None:
    candidate = Path(name_or_path).expanduser()
    if candidate.is_file():
        return str(candidate.resolve())
    found = shutil.which(name_or_path)
    if found:
        return found
    if name_or_path.lower() in {"ffmpeg", "ffmpeg.exe"}:
        try:
            import imageio_ffmpeg

            return imageio_ffmpeg.get_ffmpeg_exe()
        except (ImportError, RuntimeError, OSError):
            return None
    return None


def probe_media(path: Path) -> dict[str, Any]:
    """Return basic local metadata. Probe failures are data, never fatal ingest errors."""
    result: dict[str, Any] = {}
    ffprobe = find_executable("ffprobe")
    if ffprobe:
        completed = subprocess.run(
            [
                ffprobe,
                "-v",
                "error",
                "-show_entries",
                "format=duration:stream=codec_type,width,height,duration",
                "-of",
                "json",
                str(path),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if completed.returncode == 0:
            try:
                payload = json.loads(completed.stdout)
                streams = payload.get("streams", [])
                video_stream = next(
                    (item for item in streams if item.get("codec_type") == "video"), {}
                )
                duration = payload.get("format", {}).get("duration") or next(
                    (item.get("duration") for item in streams if item.get("duration")), None
                )
                if duration is not None and float(duration) >= 0:
                    result["duration"] = round(float(duration), 3)
                if video_stream.get("width") and video_stream.get("height"):
                    result["width"] = int(video_stream["width"])
                    result["height"] = int(video_stream["height"])
                return result
            except (ValueError, TypeError, json.JSONDecodeError):
                pass
    if path.suffix.casefold() == ".wav":
        try:
            with wave.open(str(path), "rb") as handle:
                result["duration"] = round(
                    handle.getnframes() / float(handle.getframerate()), 3
                )
        except (wave.Error, OSError, ZeroDivisionError):
            pass
    return result
