from __future__ import annotations

import subprocess
from pathlib import Path

from utils import find_executable, resolve_project_path

from .base_engine import BaseTTSEngine, TTSEngineError


class PiperEngine(BaseTTSEngine):
    def synthesize(self, text: str, output: Path) -> Path:
        command = str(self.config.get("command", "piper"))
        executable = find_executable(command)
        if not executable:
            raise TTSEngineError(
                "Piper não foi encontrado. Instale-o localmente ou selecione 'espeak'/'silent'."
            )
        model = resolve_project_path(str(self.config.get("model_path", "")), self.root)
        if not model.is_file():
            raise TTSEngineError(f"Modelo Piper não encontrado: {model}. Nenhum download foi tentado.")
        output.parent.mkdir(parents=True, exist_ok=True)
        args = [executable, "--model", str(model), "--output_file", str(output)]
        config_path = str(self.config.get("config_path", "")).strip()
        if config_path:
            config = resolve_project_path(config_path, self.root)
            if config.is_file():
                args.extend(["--config", str(config)])
        result = subprocess.run(args, input=text, text=True, encoding="utf-8", capture_output=True)
        if result.returncode:
            detail = (result.stderr or result.stdout).strip()
            raise TTSEngineError(f"Piper falhou ({result.returncode}): {detail}")
        return self.ensure_output(output)

