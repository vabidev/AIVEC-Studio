from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from scene_loader import load_scenes, load_segments
from utils import AivecError, ROOT, load_json, project_relative, save_json

from .base_engine import BaseTTSEngine, TTSEngineError
from .custom_cli_engine import CustomCliEngine
from .espeak_engine import EspeakEngine
from .piper_engine import PiperEngine
from .silent_engine import SilentEngine


ENGINE_TYPES: dict[str, type[BaseTTSEngine]] = {
    "piper": PiperEngine,
    "espeak": EspeakEngine,
    "custom_cli": CustomCliEngine,
    "silent": SilentEngine,
}


def safe_id(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", value).strip("_")
    return cleaned or "segment"


class TTSManager:
    def __init__(self, root: Path = ROOT):
        self.root = root
        self.settings_path = root / "project/config/tts_settings.json"
        self.settings = load_json(self.settings_path)

    def engine(self) -> BaseTTSEngine:
        if not self.settings.get("enabled", False):
            raise AivecError("TTS está desativado em tts_settings.json.")
        name = str(self.settings.get("engine", "silent"))
        engine_type = ENGINE_TYPES.get(name)
        if not engine_type:
            raise AivecError(f"Engine TTS desconhecida: {name}")
        config = self.settings.get("engines", {}).get(name, {})
        if not config.get("enabled", False):
            raise AivecError(f"A engine TTS '{name}' está desativada.")
        return engine_type(config, self.settings, self.root)

    def generate(self) -> list[Path]:
        engine = self.engine()
        segments_path = self.root / "project/roteiro/narration_segments.json"
        segments = load_segments(self.root)
        generated: list[Path] = []

        if segments:
            for index, segment in enumerate(segments):
                segment_id = safe_id(str(segment.get("id", f"seg_{index + 1:03d}")))
                text = str(segment.get("text", "")).strip()
                if not text:
                    raise AivecError(f"Segmento {segment_id} está sem texto.")
                output = self.root / "project/assets/generated_voice" / f"{segment_id}.wav"
                try:
                    engine.synthesize(text, output)
                except TTSEngineError as exc:
                    raise AivecError(f"Falha no segmento {segment_id}: {exc}") from exc
                segment["audio_path"] = project_relative(output, self.root)
                generated.append(output)
            save_json(segments_path, segments)
            return generated

        scenes_path = self.root / "project/roteiro/scenes.json"
        scenes = load_scenes(self.root)
        for index, scene in enumerate(scenes):
            scene_id = safe_id(str(scene.get("id", f"scene_{index + 1:03d}")))
            text = str(scene.get("narration", "")).strip()
            if not text:
                continue
            output = self.root / "project/assets/generated_voice" / f"{scene_id}.wav"
            try:
                engine.synthesize(text, output)
            except TTSEngineError as exc:
                raise AivecError(f"Falha na cena {scene_id}: {exc}") from exc
            scene["voice_audio"] = project_relative(output, self.root)
            generated.append(output)
        save_json(scenes_path, scenes)
        return generated

