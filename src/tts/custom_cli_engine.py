from __future__ import annotations

import os
import shlex
import subprocess
from pathlib import Path

from .base_engine import BaseTTSEngine, TTSEngineError


def _arguments_from_template(template: str, replacements: dict[str, str]) -> list[str]:
    try:
        tokens = shlex.split(template, posix=os.name != "nt")
    except ValueError as exc:
        raise TTSEngineError(f"command_template inválido: {exc}") from exc
    arguments = []
    for token in tokens:
        if os.name == "nt" and len(token) >= 2 and token[0] == token[-1] == '"':
            token = token[1:-1]
        for key, value in replacements.items():
            token = token.replace("{" + key + "}", value)
        arguments.append(token)
    return arguments


class CustomCliEngine(BaseTTSEngine):
    def synthesize(self, text: str, output: Path) -> Path:
        template = str(self.config.get("command_template", "")).strip()
        if not template or "{output}" not in template:
            raise TTSEngineError("custom_cli.command_template precisa conter {output}.")
        output.parent.mkdir(parents=True, exist_ok=True)
        args = _arguments_from_template(
            template,
            {
                "text": text,
                "output": str(output),
                "language": str(self.global_config.get("language", "pt-BR")),
                "voice": str(self.global_config.get("voice_name", "default")),
            },
        )
        try:
            result = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
        except FileNotFoundError as exc:
            raise TTSEngineError(f"Executável custom_cli não encontrado: {args[0]}") from exc
        if result.returncode:
            raise TTSEngineError(f"custom_cli falhou: {(result.stderr or result.stdout).strip()}")
        return self.ensure_output(output)

