from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any


class TTSEngineError(RuntimeError):
    pass


class BaseTTSEngine(ABC):
    def __init__(self, config: dict[str, Any], global_config: dict[str, Any], root: Path):
        self.config = config
        self.global_config = global_config
        self.root = root

    @abstractmethod
    def synthesize(self, text: str, output: Path) -> Path:
        """Gerar um WAV e devolver seu caminho."""

    def ensure_output(self, output: Path) -> Path:
        if not output.is_file() or output.stat().st_size < 44:
            raise TTSEngineError(f"O motor TTS não gerou um WAV válido: {output}")
        return output

