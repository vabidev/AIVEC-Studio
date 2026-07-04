from __future__ import annotations

import subprocess
from pathlib import Path

from utils import find_executable

from .base_engine import BaseTTSEngine, TTSEngineError


class EspeakEngine(BaseTTSEngine):
    def synthesize(self, text: str, output: Path) -> Path:
        executable = find_executable(str(self.config.get("command", "espeak-ng")))
        if not executable:
            raise TTSEngineError(
                "eSpeak NG não foi encontrado. Instale-o localmente ou use a engine 'silent'."
            )
        output.parent.mkdir(parents=True, exist_ok=True)
        args = [
            executable,
            "-v",
            str(self.config.get("voice", "pt-br")),
            "-s",
            str(self.config.get("speed", 165)),
            "-w",
            str(output),
            text,
        ]
        result = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if result.returncode:
            raise TTSEngineError(f"eSpeak NG falhou: {(result.stderr or result.stdout).strip()}")
        return self.ensure_output(output)

