from __future__ import annotations

import os
import subprocess
from pathlib import Path

from utils import find_executable

from .base_engine import BaseTTSEngine, TTSEngineError


class WindowsSapiEngine(BaseTTSEngine):
    """Offline TTS using voices already installed in Windows."""

    def synthesize(self, text: str, output: Path) -> Path:
        if os.name != "nt":
            raise TTSEngineError("Windows SAPI só está disponível no Windows.")
        executable = find_executable(str(self.config.get("command", "powershell.exe")))
        if not executable:
            raise TTSEngineError("PowerShell não foi encontrado para executar o Windows SAPI.")
        output.parent.mkdir(parents=True, exist_ok=True)
        environment = os.environ.copy()
        environment.update(
            {
                "AIVEC_TTS_TEXT": text,
                "AIVEC_TTS_OUTPUT": str(output.resolve()),
                "AIVEC_TTS_VOICE": str(self.config.get("voice", "")),
                "AIVEC_TTS_RATE": str(self.config.get("rate", 0)),
                "AIVEC_TTS_VOLUME": str(self.config.get("volume", 100)),
            }
        )
        script = (
            "Add-Type -AssemblyName System.Speech; "
            "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            "try { "
            "if ($env:AIVEC_TTS_VOICE) { $s.SelectVoice($env:AIVEC_TTS_VOICE) }; "
            "$s.Rate = [Math]::Max(-10, [Math]::Min(10, [int]$env:AIVEC_TTS_RATE)); "
            "$s.Volume = [Math]::Max(0, [Math]::Min(100, [int]$env:AIVEC_TTS_VOLUME)); "
            "$s.SetOutputToWaveFile($env:AIVEC_TTS_OUTPUT); "
            "$s.Speak($env:AIVEC_TTS_TEXT) "
            "} finally { $s.Dispose() }"
        )
        result = subprocess.run(
            [executable, "-NoProfile", "-NonInteractive", "-Command", script],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=environment,
        )
        if result.returncode:
            detail = (result.stderr or result.stdout).strip()
            raise TTSEngineError(f"Windows SAPI falhou: {detail}")
        return self.ensure_output(output)
