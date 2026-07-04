from __future__ import annotations

import wave
from pathlib import Path

from .base_engine import BaseTTSEngine


def write_silence(output: Path, duration: float, sample_rate: int = 22050) -> Path:
    output.parent.mkdir(parents=True, exist_ok=True)
    frames = max(1, int(duration * sample_rate))
    block = b"\x00\x00" * min(frames, sample_rate)
    remaining = frames
    with wave.open(str(output), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(sample_rate)
        while remaining:
            count = min(remaining, sample_rate)
            handle.writeframes(block[: count * 2])
            remaining -= count
    return output


class SilentEngine(BaseTTSEngine):
    def synthesize(self, text: str, output: Path) -> Path:
        words = max(1, len(text.split()))
        words_per_minute = float(self.config.get("words_per_minute", 155))
        duration = max(0.65, words / words_per_minute * 60.0)
        rate = int(self.global_config.get("sample_rate", 22050))
        return self.ensure_output(write_silence(output, duration, rate))

