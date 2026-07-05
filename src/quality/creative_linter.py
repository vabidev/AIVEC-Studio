from __future__ import annotations

import math
from collections import Counter
from pathlib import Path
from typing import Any

from ingest.manifest_builder import manifest_assets
from planning.auto_planner import keywords
from planning.edit_plan_loader import asset_index, load_edit_plan, load_manifest, load_narration_segments
from utils import ROOT, load_json

from .anti_generic_checker import QualityWarning, check_generic_language, check_template_dependence


def _narration(scene: dict[str, Any], segments: dict[str, dict[str, Any]]) -> str:
    return " ".join(str(segments.get(str(item), {}).get("text", "")) for item in scene.get("narration_segment_ids", [])).strip()


def _duration(scene: dict[str, Any], narration: str) -> float:
    value = scene.get("duration", "auto")
    return float(value) if isinstance(value, (int, float)) else max(1.2, len(narration.split()) / 2.55)


def lint_plan(plan: dict[str, Any], manifest: dict[str, Any], narration_segments: list[dict[str, Any]], style: dict[str, Any]) -> list[QualityWarning]:
    scenes = [item for item in plan.get("scenes", []) if isinstance(item, dict)]
    if not scenes:
        return [QualityWarning("plan.empty", "O plano não contém cenas.", suggestion="Rode auto-plan ou crie cenas com função narrativa.")]
    assets = manifest_assets(manifest)
    assets_by_id = asset_index(manifest)
    segments = {str(item.get("id")): item for item in narration_segments if item.get("id")}
    warnings: list[QualityWarning] = []
    resolved_ids: list[str] = []
    visual_tag_signatures: list[tuple[str, ...]] = []
    unrelated: list[str] = []
    placeholders = 0
    static_image_scenes = 0
    long_static = 0

    for scene in scenes:
        scene_id = str(scene.get("id", ""))
        narration = _narration(scene, segments)
        visual = scene.get("visual", {}) if isinstance(scene.get("visual"), dict) else {}
        mode = str(visual.get("mode", ""))
        selected: dict[str, Any] | None = None
        if mode == "asset_id":
            asset_id = str(visual.get("asset_id", ""))
            selected = assets_by_id.get(asset_id)
            if selected:
                resolved_ids.append(asset_id)
                narration_tags = set(keywords(narration))
                asset_tags = set(str(item) for item in selected.get("tags", []))
                if len(narration_tags) >= 2 and not narration_tags & asset_tags and selected.get("role") in {"background", "b_roll"}:
                    unrelated.append(scene_id)
        elif mode == "by_tag":
            signature = tuple(sorted(str(item) for item in visual.get("tags", [])))
            visual_tag_signatures.append(signature)
            if not any(set(signature) & set(item.get("tags", [])) for item in assets if item.get("type") in {"image", "video"}):
                placeholders += 1
        elif mode == "by_role":
            role = str(visual.get("role", ""))
            if role == "placeholder" or not any(item.get("role") == role for item in assets if item.get("type") in {"image", "video"}):
                placeholders += 1
        else:
            placeholders += 1
        motion = str(scene.get("motion", "none"))
        overlays = [item for item in scene.get("overlays", []) if isinstance(item, dict)]
        is_image = selected is None or selected.get("type") == "image"
        if is_image and not overlays and motion in {"none", "slow_zoom_in", "slow_zoom_out"}:
            static_image_scenes += 1
        if _duration(scene, narration) > 10 and motion == "none" and not overlays:
            long_static += 1
            warnings.append(QualityWarning("pace.long_static", "Cena longa sem movimento, overlay ou mudança visual.", scene_id, "Divida a ideia ou introduza uma mudança que explique algo."))
        caption_words = max((len(str(segments.get(str(item), {}).get("caption") or segments.get(str(item), {}).get("text", "")).split()) for item in scene.get("narration_segment_ids", [])), default=0)
        max_words = int(style.get("caption_style", {}).get("max_words_per_caption", 7))
        if caption_words > max(12, max_words * 2):
            warnings.append(QualityWarning("caption.long", "Legenda longa demais para um segmento.", scene_id, "Resuma a legenda sem apagar o sentido da fala."))
        if len(overlays) + len(scene.get("sfx", [])) > 6:
            warnings.append(QualityWarning("effects.excess", "Excesso de overlays e efeitos na mesma cena.", scene_id, "Mantenha apenas efeitos com função narrativa."))

    counts = Counter(resolved_ids)
    repeat_limit = max(2, math.ceil(len(scenes) * 0.35))
    for asset_id, count in counts.items():
        if count > repeat_limit:
            warnings.append(QualityWarning("asset.repeated", f"O asset {asset_id} aparece {count} vezes.", suggestion="Troque enquadramento, use outro asset ou transforme-o com comparação e overlays."))

    tag_counts = Counter(visual_tag_signatures)
    if visual_tag_signatures:
        signature, count = tag_counts.most_common(1)[0]
        if signature and count >= 3 and count / len(scenes) > 0.45:
            warnings.append(QualityWarning("visual.tags_repeated", f"A mesma seleção de tags ({', '.join(signature)}) domina {count} cenas.", suggestion="Varie função visual, detalhe, prova e composição."))

    motions = Counter(str(scene.get("motion", "none")) for scene in scenes)
    slow_zoom = motions["slow_zoom_in"]
    if slow_zoom >= 3 and slow_zoom / len(scenes) >= 0.4:
        warnings.append(QualityWarning("motion.slow_zoom_excess", f"slow_zoom_in aparece em {slow_zoom} de {len(scenes)} cenas.", suggestion="Alterne repouso, pan orientado pela informação e cortes internos."))
    transitions = Counter(str(scene.get("transition_out", "hard_cut")) for scene in scenes)
    fades = transitions["fade"] + transitions["crossfade"]
    if fades >= 3 and fades / len(scenes) >= 0.45:
        warnings.append(QualityWarning("transition.fade_excess", "Fade/crossfade aparece em quase metade do vídeo.", suggestion="Use corte seco na continuidade e transição suave apenas em mudança de bloco."))
    hard_cuts = transitions["hard_cut"] + transitions["none"]
    if len(scenes) >= 4 and hard_cuts / len(scenes) < 0.5:
        warnings.append(QualityWarning("transition.few_hard_cuts", "Há poucos cortes secos.", suggestion="Faça hard_cut ser o padrão e justifique efeitos fortes."))

    with_overlays = sum(bool(scene.get("overlays")) for scene in scenes)
    if len(scenes) >= 5 and with_overlays / len(scenes) < 0.2:
        warnings.append(QualityWarning("overlay.too_few", "Poucas cenas usam overlays para acrescentar contexto ou evidência.", suggestion="Use textos curtos, marcações ou comparações quando ajudarem a leitura."))
    missing_goal = [str(scene.get("id", "")) for scene in scenes if not str(scene.get("goal", "")).strip()]
    if missing_goal:
        warnings.append(QualityWarning("narrative.missing_goal", f"{len(missing_goal)} cena(s) não têm função narrativa clara.", suggestion="Preencha goal com explicar, provar, comparar, revelar ou concluir."))
    missing_reason = [str(scene.get("id", "")) for scene in scenes if not str(scene.get("editor_notes", {}).get("reason", "")).strip()]
    if missing_reason:
        warnings.append(QualityWarning("direction.missing_reason", f"{len(missing_reason)} cena(s) não justificam a decisão editorial.", suggestion="Registre um motivo específico em editor_notes.reason."))
    if placeholders / len(scenes) > 0.25:
        warnings.append(QualityWarning("visual.placeholder_excess", f"{placeholders} de {len(scenes)} cenas cairão em placeholder.", suggestion="Reaproveite assets do manifest por ID, tags ou função antes de pedir novos."))
    if unrelated:
        warnings.append(QualityWarning("visual.unrelated", f"{len(unrelated)} asset(s) de apoio não compartilham tags com a narração.", suggestion="Revise as cenas: " + ", ".join(unrelated[:5])))
    if len(scenes) >= 4 and static_image_scenes / len(scenes) > 0.7:
        warnings.append(QualityWarning("visual.slideshow", "O plano tem forte aparência de slideshow narrado.", suggestion="Inclua vídeo, sequência de detalhes, prints anotados, comparação ou mudança interna com função."))
    if len(scenes) >= 5 and (not plan.get("source_texts") or missing_goal or missing_reason or static_image_scenes / len(scenes) > 0.7):
        warnings.append(QualityWarning("mass_production.risk", "O plano tem sinais de vídeo produzido em massa e pouco transformativo.", suggestion="Acrescente análise, demonstração, contexto próprio e escolhas específicas ao tema."))

    enriched = [{**scene, "narration": _narration(scene, segments)} for scene in scenes]
    warnings.extend(check_generic_language(enriched))
    warnings.extend(check_template_dependence(enriched))
    return warnings


def lint_scenes(scenes: list[dict[str, Any]], video: dict[str, Any], style: dict[str, Any], tts: dict[str, Any] | None = None) -> list[QualityWarning]:
    return lint_plan({"scenes": scenes}, {"assets": []}, [], style)


def run_creative_linter(root: Path = ROOT) -> list[QualityWarning]:
    plan = load_edit_plan(root)
    manifest = load_manifest(root)
    segments = load_narration_segments(root)
    style = load_json(root / "project/config/style_settings.json")
    return lint_plan(plan, manifest, segments, style)
