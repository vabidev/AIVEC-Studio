from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ingest.asset_scanner import SUPPORTED_EXTENSIONS
from ingest.manifest_builder import manifest_assets
from ingest.tagger import VISUAL_ROLES
from utils import AivecError, ROOT, load_json, parse_resolution, resolve_project_path

from .edit_plan_loader import asset_index


MOTIONS = {"none", "slow_zoom_in", "slow_zoom_out", "pan_left", "pan_right", "pan_up", "pan_down", "quick_zoom", "auto"}
TRANSITIONS = {"none", "hard_cut", "fade", "crossfade", "dip_to_black", "quick_zoom", "glitch_light"}
FORMATS = {"youtube_16_9": 16 / 9, "shorts_9_16": 9 / 16, "tiktok_9_16": 9 / 16, "square_1_1": 1.0}


@dataclass
class ValidationIssue:
    severity: str
    code: str
    message: str
    location: str = ""

    def format(self) -> str:
        place = f" ({self.location})" if self.location else ""
        return f"[{self.severity.upper()}] {self.code}: {self.message}{place}"


def _json(root: Path, relative: str, issues: list[ValidationIssue], required: bool = True) -> Any:
    path = root / relative
    if not path.is_file():
        if required:
            issues.append(ValidationIssue("error", "file.missing", "Arquivo obrigatório ausente.", relative))
        return None
    try:
        return load_json(path)
    except AivecError as exc:
        issues.append(ValidationIssue("error", "json.invalid", str(exc), relative))
        return None


def _validate_config(root: Path, issues: list[ValidationIssue]) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    video = _json(root, "project/config/video_settings.json", issues) or {}
    style = _json(root, "project/config/style_settings.json", issues) or {}
    tts = _json(root, "project/config/tts_settings.json", issues) or {}
    for name, value in (("video", video), ("style", style), ("tts", tts)):
        if not isinstance(value, dict):
            issues.append(ValidationIssue("error", f"config.{name}", "A configuração deve ser um objeto JSON."))
    if not isinstance(video, dict):
        video = {}
    if not isinstance(style, dict):
        style = {}
    if not isinstance(tts, dict):
        tts = {}
    try:
        width, height = parse_resolution(str(video.get("resolution", "")))
        format_name = str(video.get("format", "youtube_16_9"))
        if format_name not in FORMATS:
            issues.append(ValidationIssue("error", "video.format", f"Formato desconhecido: {format_name}"))
        elif abs(width / height - FORMATS[format_name]) > 0.025:
            issues.append(ValidationIssue("warning", "video.aspect", "A resolução não corresponde ao formato declarado."))
    except AivecError as exc:
        issues.append(ValidationIssue("error", "video.resolution", str(exc)))
    fps = video.get("fps")
    if not isinstance(fps, (int, float)) or not 1 <= float(fps) <= 120:
        issues.append(ValidationIssue("error", "video.fps", "FPS deve estar entre 1 e 120."))
    engine = str(tts.get("engine", "silent"))
    if engine not in {"auto", "piper", "espeak", "custom_cli", "edge_tts", "edge_tts_wsl", "silent", "windows_sapi"}:
        issues.append(ValidationIssue("error", "tts.engine", f"Engine desconhecida: {engine}"))
    elif engine != "auto" and not isinstance(tts.get("engines", {}).get(engine), dict):
        issues.append(ValidationIssue("error", "tts.config", f"Configuração ausente para a engine {engine}."))
    elif engine != "auto" and not tts.get("engines", {}).get(engine, {}).get("enabled", False):
        issues.append(ValidationIssue("error", "tts.disabled", f"A engine {engine} está desativada."))
    return video, style, tts


def _validate_assets(root: Path, manifest: Any, issues: list[ValidationIssue]) -> dict[str, dict[str, Any]]:
    assets = manifest_assets(manifest)
    seen: set[str] = set()
    for index, asset in enumerate(assets):
        location = f"asset_manifest.assets[{index}]"
        asset_id = str(asset.get("id", ""))
        asset_type = str(asset.get("type", ""))
        if not asset_id or asset_id in seen:
            issues.append(ValidationIssue("error", "asset.id", "ID ausente ou duplicado.", location))
        seen.add(asset_id)
        if asset_type not in SUPPORTED_EXTENSIONS:
            issues.append(ValidationIssue("error", "asset.type", f"Tipo não suportado: {asset_type}", location))
            continue
        path_value = str(asset.get("path", ""))
        path = resolve_project_path(path_value, root)
        if not path.is_file():
            issues.append(ValidationIssue("error", "asset.missing", f"Arquivo não encontrado: {path_value}", location))
        extension = str(asset.get("extension", path.suffix)).casefold()
        if extension not in SUPPORTED_EXTENSIONS[asset_type]:
            issues.append(ValidationIssue("error", "asset.extension", f"Extensão incompatível: {extension}", location))
        if asset_type in {"image", "video"} and asset.get("width") and asset.get("height"):
            if int(asset["width"]) < 64 or int(asset["height"]) < 64:
                issues.append(ValidationIssue("warning", "asset.resolution", "Asset visual tem resolução muito baixa.", location))
    return asset_index(manifest if isinstance(manifest, dict) else {"assets": assets})


def _matches(assets: list[dict[str, Any]], visual: dict[str, Any]) -> list[dict[str, Any]]:
    mode = visual.get("mode")
    if mode == "by_tag":
        tags = set(str(item) for item in visual.get("tags", []))
        return [item for item in assets if item.get("type") in {"image", "video"} and tags & set(item.get("tags", []))]
    if mode == "by_role":
        return [item for item in assets if item.get("type") in {"image", "video"} and item.get("role") == visual.get("role")]
    return []


def validate_project(root: Path = ROOT) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    video, style, tts = _validate_config(root, issues)
    manifest = _json(root, "project/generated/asset_manifest.json", issues)
    plan = _json(root, "project/generated/edit_plan.json", issues)
    segments = _json(root, "project/generated/narration_segments.json", issues, required=False) or []
    if manifest is None or plan is None:
        return issues
    if not isinstance(manifest, (dict, list)) or (
        isinstance(manifest, dict) and not isinstance(manifest.get("assets"), list)
    ):
        issues.append(
            ValidationIssue(
                "error",
                "manifest.structure",
                "asset_manifest.json precisa conter a lista assets.",
            )
        )
        return issues
    index = _validate_assets(root, manifest, issues)
    assets = manifest_assets(manifest)
    if not isinstance(plan, dict) or not isinstance(plan.get("scenes"), list):
        issues.append(ValidationIssue("error", "plan.structure", "edit_plan.json precisa conter um objeto com scenes."))
        return issues
    segment_index = {
        str(item.get("id")): item for item in segments if isinstance(item, dict) and item.get("id")
    } if isinstance(segments, list) else {}
    seen_scenes: set[str] = set()
    max_caption_words = int(style.get("caption_style", {}).get("max_words_per_caption", 7))
    for scene_number, scene in enumerate(plan["scenes"]):
        location = f"edit_plan.scenes[{scene_number}]"
        if not isinstance(scene, dict):
            issues.append(ValidationIssue("error", "scene.type", "Cena deve ser um objeto.", location))
            continue
        scene_id = str(scene.get("id", ""))
        if not scene_id or scene_id in seen_scenes:
            issues.append(ValidationIssue("error", "scene.id", "ID ausente ou duplicado.", location))
        seen_scenes.add(scene_id)
        duration = scene.get("duration", "auto")
        if duration != "auto" and (not isinstance(duration, (int, float)) or float(duration) <= 0):
            issues.append(ValidationIssue("error", "scene.duration", "Use auto ou um número positivo.", location))
        motion = str(scene.get("motion", "none"))
        if motion not in MOTIONS:
            issues.append(ValidationIssue("error", "scene.motion", f"Movimento inválido: {motion}", location))
        for key in ("transition_in", "transition_out"):
            transition = str(scene.get(key, "hard_cut"))
            if transition not in TRANSITIONS:
                issues.append(ValidationIssue("error", "scene.transition", f"Transição inválida: {transition}", f"{location}.{key}"))
        visual = scene.get("visual")
        if not isinstance(visual, dict):
            issues.append(ValidationIssue("error", "scene.visual", "Cena sem seletor visual.", location))
        else:
            mode = str(visual.get("mode", ""))
            if mode == "asset_id":
                asset_id = str(visual.get("asset_id", ""))
                asset = index.get(asset_id)
                if not asset:
                    issues.append(ValidationIssue("warning", "visual.missing", f"Asset {asset_id!r} não existe; o render usará placeholder.", location))
                elif asset.get("type") not in {"image", "video"}:
                    issues.append(ValidationIssue("error", "visual.incompatible", f"Asset {asset_id} não é imagem ou vídeo.", location))
            elif mode == "by_tag":
                if not visual.get("tags"):
                    issues.append(ValidationIssue("error", "visual.tags", "Seleção by_tag exige tags.", location))
                elif not _matches(assets, visual):
                    issues.append(ValidationIssue("warning", "visual.no_match", "Nenhum asset combina com as tags; será usado placeholder.", location))
            elif mode == "by_role":
                role = str(visual.get("role", ""))
                if role not in VISUAL_ROLES:
                    issues.append(ValidationIssue("error", "visual.role", f"Role inválida: {role}", location))
                elif role != "placeholder" and not _matches(assets, visual):
                    issues.append(ValidationIssue("warning", "visual.no_match", "Nenhum asset combina com a função; será usado placeholder.", location))
            else:
                issues.append(ValidationIssue("error", "visual.mode", f"Modo visual inválido: {mode}", location))
        narration_ids = scene.get("narration_segment_ids", [])
        if not narration_ids:
            issues.append(ValidationIssue("warning", "scene.narration", "Cena sem segmentos de narração.", location))
        for segment_id in narration_ids:
            segment = segment_index.get(str(segment_id))
            if not segment:
                issues.append(ValidationIssue("error", "segment.missing", f"Segmento inexistente: {segment_id}", location))
                continue
            caption = str(segment.get("caption") or segment.get("text") or "")
            if len(caption.split()) > max(12, max_caption_words * 2):
                issues.append(ValidationIssue("warning", "caption.long", f"Legenda do segmento {segment_id} está longa.", location))
            audio_value = str(segment.get("audio_path", ""))
            if tts.get("enabled", False) and not audio_value:
                issues.append(ValidationIssue("warning", "audio.missing", f"Segmento {segment_id} ainda não tem áudio; rode tts.", location))
            elif audio_value and not resolve_project_path(audio_value, root).is_file():
                issues.append(ValidationIssue("error", "audio.missing", f"Áudio não encontrado: {audio_value}", location))
    music_id = str(plan.get("music", {}).get("asset_id", "")) if isinstance(plan.get("music"), dict) else ""
    if music_id and (music_id not in index or index[music_id].get("type") != "music"):
        issues.append(ValidationIssue("error", "music.asset", f"Asset de música inválido: {music_id}"))
    return issues


def has_errors(issues: list[ValidationIssue]) -> bool:
    return any(issue.severity == "error" for issue in issues)
