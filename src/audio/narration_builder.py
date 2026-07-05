from __future__ import annotations

import subprocess
import wave
from pathlib import Path

from utils import AivecError, find_executable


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
            chunks.append(b"\x00" * round(pause * current[2]) * current[0] * current[1])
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
        filters.append(f"[{index}:a]aresample={sample_rate},aformat=sample_fmts=s16:channel_layouts=mono[a{index}]")
        labels.append(f"[a{index}]")
        if pause > 0:
            filters.append(f"anullsrc=r={sample_rate}:cl=mono,atrim=duration={pause:.6f}[p{index}]")
            labels.append(f"[p{index}]")
    filters.append("".join(labels) + f"concat=n={len(labels)}:v=0:a=1[out]")
    command.extend(["-filter_complex", ";".join(filters), "-map", "[out]", "-c:a", "pcm_s16le", str(output)])
    output.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        raise AivecError(f"FFmpeg falhou ao concatenar narração: {result.stderr.strip()}")
    return output
