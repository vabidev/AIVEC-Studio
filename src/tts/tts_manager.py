from __future__ import annotations

import os
import re
from pathlib import Path

from utils import AivecError, ROOT, find_executable, load_json, project_relative, resolve_project_path, save_json

from .base_engine import BaseTTSEngine, TTSEngineError
from .custom_cli_engine import CustomCliEngine
from .edge_tts_engine import EdgeTTSEngine, find_native_edge_tts
from .edge_tts_wsl_engine import EdgeTTSWslEngine
from .espeak_engine import EspeakEngine
from .piper_engine import PiperEngine
from .silent_engine import SilentEngine
from .windows_sapi_engine import WindowsSapiEngine


ENGINE_TYPES: dict[str, type[BaseTTSEngine]] = {
    "piper": PiperEngine,
    "espeak": EspeakEngine,
    "custom_cli": CustomCliEngine,
    "edge_tts": EdgeTTSEngine,
    "edge_tts_wsl": EdgeTTSWslEngine,
    "silent": SilentEngine,
    "windows_sapi": WindowsSapiEngine,
}


def safe_id(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", value).strip("_")
    return cleaned or "segment"


class TTSManager:
    def __init__(self, root: Path = ROOT):
        self.root = root
        self.settings = load_json(root / "project/config/tts_settings.json")
        self.active_engine_name = ""

    def resolve_engine_name(self) -> str:
        configured = str(self.settings.get("engine", "auto"))
        if configured != "auto":
            return configured
        engines = self.settings.get("engines", {})
        edge = engines.get("edge_tts", {})
        if edge.get("enabled", False):
            if os.name == "nt":
                wsl_config = edge.get("windows_wsl", {})
                if find_executable(str(wsl_config.get("wsl_command", "wsl.exe"))):
                    return "edge_tts"
            else:
                native = edge.get("linux_native", {})
                if find_native_edge_tts(str(native.get("command", "edge-tts"))) and find_executable(
                    str(native.get("ffmpeg_command", "ffmpeg"))
                ):
                    return "edge_tts"
        piper = engines.get("piper", {})
        if (
            piper.get("enabled", False)
            and find_executable(str(piper.get("command", "piper")))
            and resolve_project_path(str(piper.get("model_path", "")), self.root).is_file()
        ):
            return "piper"
        sapi = engines.get("windows_sapi", {})
        if os.name == "nt" and sapi.get("enabled", False) and find_executable(str(sapi.get("command", "powershell.exe"))):
            return "windows_sapi"
        espeak = engines.get("espeak", {})
        if espeak.get("enabled", False) and find_executable(str(espeak.get("command", "espeak-ng"))):
            return "espeak"
        return "silent"

    def engine(self) -> BaseTTSEngine:
        if not self.settings.get("enabled", False):
            raise AivecError("TTS está desativado em tts_settings.json.")
        name = self.resolve_engine_name()
        self.active_engine_name = name
        engine_type = ENGINE_TYPES.get(name)
        if not engine_type:
            raise AivecError(f"Engine TTS desconhecida: {name}")
        config = self.settings.get("engines", {}).get(name, {})
        if not config.get("enabled", False):
            raise AivecError(f"A engine TTS '{name}' está desativada.")
        return engine_type(config, self.settings, self.root)

    def generate(self) -> list[Path]:
        engine = self.engine()
        segments_path = self.root / "project/generated/narration_segments.json"
        if segments_path.is_file():
            segments = load_json(segments_path)
            if not isinstance(segments, list) or not segments:
                raise AivecError("narration_segments.json deve conter uma lista não vazia.")
        else:
            from planning.auto_planner import ensure_narration_segments

            segments = ensure_narration_segments(self.root)
        output_dir = self.root / "project/input/audio/narration/generated"
        generated: list[Path] = []
        for index, segment in enumerate(segments):
            segment_id = safe_id(str(segment.get("id", f"seg_{index + 1:03d}")))
            text = str(segment.get("text", "")).strip()
            if not text:
                raise AivecError(f"Segmento {segment_id} está sem texto.")
            output = output_dir / f"{segment_id}.wav"
            try:
                engine.synthesize(text, output)
            except TTSEngineError as exc:
                raise AivecError(f"Falha no segmento {segment_id}: {exc}") from exc
            segment["audio_path"] = project_relative(output, self.root)
            generated.append(output)
        save_json(self.root / "project/generated/narration_segments.json", segments)
        return generated
