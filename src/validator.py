from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from scene_loader import load_scenes, load_settings
from utils import AivecError, ROOT, load_json, parse_resolution, resolve_project_path


@dataclass
class ValidationIssue:
    severity: str
    code: str
    message: str
    location: str = ""

    def format(self) -> str:
        place = f" ({self.location})" if self.location else ""
        return f"[{self.severity.upper()}] {self.code}: {self.message}{place}"


REQUIRED_JSON = (
    "project/config/video_settings.json",
    "project/config/style_settings.json",
    "project/config/tts_settings.json",
    "project/roteiro/scenes.json",
)


def _asset_issue(
    issues: list[ValidationIssue], value: str, location: str, root: Path, required: bool = True
) -> None:
    if not value:
        if required:
            issues.append(ValidationIssue("error", "asset.empty", "Caminho de asset vazio.", location))
        return
    path = resolve_project_path(value, root)
    if not path.is_file():
        issues.append(
            ValidationIssue("error", "asset.missing", f"Arquivo não encontrado: {value}", location)
        )


def validate_project(root: Path = ROOT) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    for relative in REQUIRED_JSON:
        path = root / relative
        if not path.is_file():
            issues.append(ValidationIssue("error", "config.missing", "Arquivo obrigatório ausente.", relative))
            continue
        try:
            load_json(path)
        except AivecError as exc:
            issues.append(ValidationIssue("error", "json.invalid", str(exc), relative))

    if any(issue.code in {"config.missing", "json.invalid"} for issue in issues):
        return issues

    try:
        scenes = load_scenes(root)
        video, style, tts = load_settings(root)
    except AivecError as exc:
        return issues + [ValidationIssue("error", "load.failed", str(exc))]

    try:
        width, height = parse_resolution(video.get("resolution", ""))
        expected = {
            "youtube_16_9": (16, 9),
            "shorts_9_16": (9, 16),
            "tiktok_9_16": (9, 16),
            "square_1_1": (1, 1),
        }
        format_name = video.get("format", "youtube_16_9")
        if format_name not in expected:
            issues.append(ValidationIssue("error", "video.format", f"Formato desconhecido: {format_name}"))
        else:
            ratio = expected[format_name]
            if abs(width / height - ratio[0] / ratio[1]) > 0.025:
                issues.append(
                    ValidationIssue("warning", "video.aspect", "A resolução não corresponde ao formato declarado.")
                )
    except AivecError as exc:
        issues.append(ValidationIssue("error", "video.resolution", str(exc)))

    fps = video.get("fps")
    if not isinstance(fps, (int, float)) or not 1 <= float(fps) <= 120:
        issues.append(ValidationIssue("error", "video.fps", "FPS deve estar entre 1 e 120."))

    seen_ids: set[str] = set()
    for index, scene in enumerate(scenes):
        location = f"scenes[{index}]"
        if not isinstance(scene, dict):
            issues.append(ValidationIssue("error", "scene.type", "Cena deve ser um objeto.", location))
            continue
        scene_id = str(scene.get("id", "")).strip()
        if not scene_id:
            issues.append(ValidationIssue("error", "scene.id", "Cena sem id.", location))
        elif scene_id in seen_ids:
            issues.append(ValidationIssue("error", "scene.id_duplicate", f"ID duplicado: {scene_id}", location))
        seen_ids.add(scene_id)

        visuals = scene.get("visuals")
        if not isinstance(visuals, list) or not visuals:
            issues.append(ValidationIssue("error", "scene.visual", "Cena sem visual.", location))
        else:
            for visual_index, visual in enumerate(visuals):
                visual_location = f"{location}.visuals[{visual_index}]"
                if not isinstance(visual, dict):
                    issues.append(ValidationIssue("error", "visual.type", "Visual deve ser um objeto.", visual_location))
                    continue
                visual_type = visual.get("type", "image")
                if visual_type in {"image", "video"}:
                    _asset_issue(issues, str(visual.get("path", "")), visual_location, root)
                elif visual_type not in {"color", "text"}:
                    issues.append(
                        ValidationIssue("error", "visual.unsupported", f"Tipo visual não suportado: {visual_type}", visual_location)
                    )

        duration = scene.get("duration", "auto")
        if duration != "auto" and (not isinstance(duration, (int, float)) or float(duration) <= 0):
            issues.append(ValidationIssue("error", "scene.duration", "Use 'auto' ou número positivo.", location))
        if duration == "auto" and not scene.get("narration") and not scene.get("voice_audio"):
            issues.append(
                ValidationIssue(
                    "error", "scene.timing", "Duração automática exige narração ou voice_audio.", location
                )
            )
        if scene.get("voice_audio"):
            _asset_issue(issues, str(scene["voice_audio"]), f"{location}.voice_audio", root)
        for sfx_index, sfx in enumerate(scene.get("sfx", [])):
            if isinstance(sfx, dict):
                _asset_issue(issues, str(sfx.get("path", "")), f"{location}.sfx[{sfx_index}]", root)
        for overlay_index, overlay in enumerate(scene.get("overlays", [])):
            if isinstance(overlay, dict) and overlay.get("type") == "image":
                _asset_issue(issues, str(overlay.get("path", "")), f"{location}.overlays[{overlay_index}]", root)

    engine = str(tts.get("engine", ""))
    engines = tts.get("engines", {})
    if tts.get("enabled", False):
        if engine not in {"piper", "espeak", "custom_cli", "silent"}:
            issues.append(ValidationIssue("error", "tts.engine", f"Engine TTS desconhecida: {engine}"))
        elif not isinstance(engines.get(engine), dict):
            issues.append(ValidationIssue("error", "tts.config", f"Configuração ausente para {engine}."))
        elif not engines[engine].get("enabled", False):
            issues.append(ValidationIssue("error", "tts.disabled", f"Engine {engine} está desativada."))
        if engine == "piper":
            config = engines.get("piper", {})
            _asset_issue(issues, str(config.get("model_path", "")), "tts.piper.model_path", root)
        if engine == "custom_cli" and "{output}" not in str(engines.get("custom_cli", {}).get("command_template", "")):
            issues.append(ValidationIssue("error", "tts.template", "custom_cli precisa conter {output}."))

    font = str(style.get("caption_style", {}).get("font", ""))
    if ("/" in font or "\\" in font or Path(font).suffix.lower() in {".ttf", ".otf"}) and not resolve_project_path(font, root).is_file():
        issues.append(ValidationIssue("error", "font.missing", f"Fonte customizada não encontrada: {font}"))
    return issues


def has_errors(issues: list[ValidationIssue]) -> bool:
    return any(issue.severity == "error" for issue in issues)

