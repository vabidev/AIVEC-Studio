from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from utils import find_executable

from .base_engine import BaseTTSEngine, TTSEngineError


def find_native_edge_tts(command: str) -> str | None:
    found = find_executable(command)
    if found:
        return found
    # Não resolver o symlink do Python: em venvs Linux ele apontaria para
    # /usr/bin e perderíamos os executáveis instalados em .venv/bin.
    sibling = Path(sys.executable).parent / command
    if sibling.is_file():
        return str(sibling)
    return None


def windows_path_to_wsl(path: Path) -> str:
    resolved = str(path.resolve())
    drive, tail = os.path.splitdrive(resolved)
    if not drive:
        return resolved.replace("\\", "/")
    clean_tail = tail.lstrip("\\/").replace("\\", "/")
    return f"/mnt/{drive[0].lower()}/{clean_tail}"


def _completed(command: list[str], failure: str) -> None:
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode:
        detail = (result.stderr or result.stdout).strip()
        raise TTSEngineError(f"{failure}: {detail}")


class EdgeTTSEngine(BaseTTSEngine):
    """Use Edge TTS through Debian/WSL on Windows or directly on native Linux."""

    def _speech_options(self) -> list[str]:
        return [
            "--voice",
            str(self.config.get("voice", "pt-BR-AntonioNeural")),
            f"--rate={self.config.get('rate', '+0%')}",
            f"--volume={self.config.get('volume', '+0%')}",
            f"--pitch={self.config.get('pitch', '+0Hz')}",
        ]

    def _native_commands(
        self, text: str, temporary_mp3: Path, output: Path
    ) -> tuple[list[str], list[str]]:
        native: dict[str, Any] = self.config.get("linux_native", {})
        edge_tts = find_native_edge_tts(str(native.get("command", "edge-tts")))
        ffmpeg = find_executable(str(native.get("ffmpeg_command", "ffmpeg")))
        if not edge_tts:
            raise TTSEngineError(
                "edge-tts não foi encontrado no Linux. Instale requirements-edge-tts.txt."
            )
        if not ffmpeg:
            raise TTSEngineError("FFmpeg não foi encontrado no Linux.")
        generate = [
            edge_tts,
            *self._speech_options(),
            "--text",
            text,
            "--write-media",
            str(temporary_mp3),
        ]
        convert = [
            ffmpeg,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(temporary_mp3),
            "-ar",
            str(self.global_config.get("sample_rate", 22050)),
            "-ac",
            "1",
            "-c:a",
            "pcm_s16le",
            str(output),
        ]
        return generate, convert

    def _wsl_commands(
        self, text: str, temporary_mp3: Path, output: Path
    ) -> tuple[list[str], list[str]]:
        wsl_config: dict[str, Any] = self.config.get("windows_wsl", {})
        wsl = find_executable(str(wsl_config.get("wsl_command", "wsl.exe")))
        if not wsl:
            raise TTSEngineError("wsl.exe não foi encontrado no Windows.")
        distro = str(wsl_config.get("distro", "Debian"))
        edge_tts = str(
            wsl_config.get(
                "command", "/home/vab/.local/share/aivec-edge-tts/bin/edge-tts"
            )
        )
        ffmpeg = str(wsl_config.get("ffmpeg_command", "/usr/bin/ffmpeg"))
        prefix = [wsl, "-d", distro, "--"]
        generate = [
            *prefix,
            edge_tts,
            *self._speech_options(),
            "--text",
            text,
            "--write-media",
            windows_path_to_wsl(temporary_mp3),
        ]
        convert = [
            *prefix,
            ffmpeg,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            windows_path_to_wsl(temporary_mp3),
            "-ar",
            str(self.global_config.get("sample_rate", 22050)),
            "-ac",
            "1",
            "-c:a",
            "pcm_s16le",
            windows_path_to_wsl(output),
        ]
        return generate, convert

    def synthesize(self, text: str, output: Path) -> Path:
        output.parent.mkdir(parents=True, exist_ok=True)
        temporary_mp3 = output.with_suffix(".edge.mp3")
        try:
            if os.name == "nt":
                generate, convert = self._wsl_commands(text, temporary_mp3, output)
                backend = "Debian/WSL"
            else:
                generate, convert = self._native_commands(text, temporary_mp3, output)
                backend = "Linux nativo"
            _completed(
                generate,
                f"Edge TTS no {backend} falhou; verifique a internet e a voz configurada",
            )
            _completed(convert, f"FFmpeg no {backend} não converteu o áudio")
            return self.ensure_output(output)
        finally:
            temporary_mp3.unlink(missing_ok=True)
