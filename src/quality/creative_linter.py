from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any

from scene_loader import duration_hint, load_scenes, load_settings
from utils import ROOT

from .anti_generic_checker import QualityWarning, check_generic_language, check_template_dependence


def _primary_motion(scene: dict[str, Any]) -> str:
    visuals = scene.get("visuals", [])
    if not visuals or not isinstance(visuals[0], dict):
        return "none"
    return str(visuals[0].get("motion", "none"))


def lint_scenes(
    scenes: list[dict[str, Any]],
    video: dict[str, Any],
    style: dict[str, Any],
    tts: dict[str, Any] | None = None,
) -> list[QualityWarning]:
    warnings: list[QualityWarning] = []
    max_words = int(style.get("caption_style", {}).get("max_words_per_caption", 7))
    default_duration = float(video.get("default_image_duration", 5))
    caption_mode = str((tts or {}).get("caption_mode", "segment"))

    for scene in scenes:
        scene_id = str(scene.get("id", ""))
        duration = duration_hint(scene, default_duration)
        visuals = [item for item in scene.get("visuals", []) if isinstance(item, dict)]
        overlays = [item for item in scene.get("overlays", []) if isinstance(item, dict)]
        moving = any(str(item.get("motion", "none")) not in {"none", ""} for item in visuals)
        if duration > 10 and len(visuals) <= 1 and not overlays and not moving:
            warnings.append(
                QualityWarning(
                    "pace.long_static",
                    "Cena com mais de 10 segundos sem overlay, movimento ou mudança visual.",
                    scene_id,
                    "Divida a ideia ou introduza uma mudança que explique algo novo.",
                )
            )
        caption = str(scene.get("captions", {}).get("text") or scene.get("narration") or "")
        if caption_mode != "short_chunks" and len(caption.split()) > max(12, max_words * 2):
            warnings.append(
                QualityWarning(
                    "caption.long",
                    "Legenda potencialmente longa demais para uma única entrada.",
                    scene_id,
                    "Use narration_segments.json e caption_mode short_chunks.",
                )
            )
        effect_count = len(overlays) + len(scene.get("sfx", []))
        if effect_count > 7:
            warnings.append(
                QualityWarning(
                    "effects.excess",
                    "Muitos overlays e efeitos sonoros concorrem pela atenção.",
                    scene_id,
                    "Mantenha apenas efeitos que mudem a leitura da cena.",
                )
            )

    motions = [_primary_motion(scene) for scene in scenes]
    for index in range(max(0, len(motions) - 2)):
        if motions[index] == motions[index + 1] == motions[index + 2] and motions[index] != "none":
            warnings.append(
                QualityWarning(
                    "motion.repeated",
                    "Muitas cenas seguidas usam o mesmo movimento visual.",
                    str(scenes[index + 2].get("id", "")),
                    "Varie só quando a função narrativa pedir; uma cena estática também pode criar contraste.",
                )
            )
            break

    transitions = [str(scene.get("transition_out", video.get("default_transition", "hard_cut"))) for scene in scenes]
    transition_counts = Counter(transitions)
    for name, count in transition_counts.items():
        if name not in {"hard_cut", "none"} and count >= 3 and count / max(1, len(scenes)) > 0.55:
            warnings.append(
                QualityWarning(
                    "transition.repeated",
                    f"Transição {name} repetida {count} vezes.",
                    suggestion="Reserve transições para mudanças reais de assunto, tempo, lugar ou tom.",
                )
            )

    intensities = [scene.get("editor_notes", {}).get("visual_intensity") for scene in scenes]
    known_intensities = [value for value in intensities if isinstance(value, (int, float))]
    if len(known_intensities) >= 4 and len(set(known_intensities)) == 1:
        warnings.append(
            QualityWarning(
                "rhythm.flat_intensity",
                "Muitas cenas têm a mesma intensidade visual.",
                suggestion="Crie contraste entre explicação, impacto, respiro e conclusão.",
            )
        )

    image_only = sum(
        1
        for scene in scenes
        if scene.get("visuals")
        and all(str(item.get("type", "image")) in {"image", "color"} for item in scene.get("visuals", []) if isinstance(item, dict))
    )
    if len(scenes) >= 4 and image_only / len(scenes) > 0.75:
        warnings.append(
            QualityWarning(
                "visual.static_dependence",
                "O vídeo parece depender demais de imagens estáticas.",
                suggestion="Acrescente prints anotados, comparações, gráficos próprios ou detalhes em sequência.",
            )
        )

    paces = {str(scene.get("editor_notes", {}).get("pace", "")) for scene in scenes}
    if len(scenes) >= 5 and len(paces - {""}) <= 1:
        warnings.append(
            QualityWarning(
                "rhythm.no_break",
                "Faltam momentos claros de quebra de ritmo.",
                suggestion="Alterne explicação, surpresa, exemplo, comparação, pausa e conclusão.",
            )
        )

    first_duration = duration_hint(scenes[0], default_duration) if scenes else 0
    first = scenes[0] if scenes else {}
    if scenes and first_duration > 5 and not first.get("overlays") and len(first.get("visuals", [])) <= 1:
        warnings.append(
            QualityWarning(
                "retention.weak_hook",
                "Os primeiros cinco segundos não mostram uma mudança ou âncora visual clara.",
                str(first.get("id", "")),
                "Abra com pergunta específica, demonstração, contraste ou consequência concreta.",
            )
        )
    warnings.extend(check_generic_language(scenes))
    warnings.extend(check_template_dependence(scenes))
    return warnings


def run_creative_linter(root: Path = ROOT) -> list[QualityWarning]:
    scenes = load_scenes(root)
    video, style, tts = load_settings(root)
    return lint_scenes(scenes, video, style, tts)
