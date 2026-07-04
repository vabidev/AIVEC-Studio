from __future__ import annotations

import json
import subprocess
import wave
from pathlib import Path

from utils import AivecError, find_executable


def probe_duration(path: Path) -> float:
    if not path.is_file():
        raise AivecError(f"Áudio não encontrado: {path}")
    ffprobe = find_executable("ffprobe")
    if ffprobe:
        result = subprocess.run(
            [
                ffprobe,
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "json",
                str(path),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if result.returncode == 0:
            try:
                duration = float(json.loads(result.stdout)["format"]["duration"])
                if duration > 0:
                    return duration
            except (KeyError, TypeError, ValueError, json.JSONDecodeError):
                pass
    if path.suffix.lower() == ".wav":
        try:
            with wave.open(str(path), "rb") as handle:
                return handle.getnframes() / float(handle.getframerate())
        except (wave.Error, OSError) as exc:
            raise AivecError(f"Não foi possível medir {path}: {exc}") from exc
    raise AivecError("ffprobe não foi encontrado e o arquivo não é um WAV PCM legível.")

