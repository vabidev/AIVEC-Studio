from __future__ import annotations

from dataclasses import dataclass
from typing import Any


GENERIC_PHRASES = (
    "isso é incrível",
    "você não vai acreditar",
    "vai mudar tudo",
    "segredo revelado",
    "ninguém te conta",
    "prepare-se para",
    "no mundo de hoje",
    "em um mundo cada vez mais",
    "revolucionário",
    "imperdível",
)


@dataclass
class QualityWarning:
    code: str
    message: str
    scene_id: str = ""
    suggestion: str = ""

    def format(self) -> str:
        location = f" [{self.scene_id}]" if self.scene_id else ""
        suggestion = f" Sugestão: {self.suggestion}" if self.suggestion else ""
        return f"[AVISO] {self.code}{location}: {self.message}{suggestion}"


def check_generic_language(scenes: list[dict[str, Any]]) -> list[QualityWarning]:
    warnings: list[QualityWarning] = []
    for scene in scenes:
        scene_id = str(scene.get("id", ""))
        narration = str(scene.get("narration", "")).casefold()
        found = [phrase for phrase in GENERIC_PHRASES if phrase in narration]
        if found:
            warnings.append(
                QualityWarning(
                    "language.generic",
                    f"Frase genérica ou sensacionalista detectada: {', '.join(found)}.",
                    scene_id,
                    "Troque promessa vaga por fato, demonstração, contraste ou pergunta específica.",
                )
            )
    return warnings


def check_template_dependence(scenes: list[dict[str, Any]]) -> list[QualityWarning]:
    if not scenes:
        return []
    signatures = []
    for scene in scenes:
        visual = scene.get("visual", {}) if isinstance(scene.get("visual"), dict) else {}
        visuals = (str(visual.get("mode", "missing")), str(visual.get("role", visual.get("asset_id", ""))))
        overlays = tuple(str(item.get("type", "text")) for item in scene.get("overlays", []) if isinstance(item, dict))
        signatures.append((visuals, overlays))
    dominant = max(signatures.count(signature) for signature in set(signatures))
    if len(scenes) >= 4 and dominant / len(scenes) >= 0.75:
        return [
            QualityWarning(
                "structure.template",
                "A mesma combinação de visuais e overlays domina quase todo o vídeo.",
                suggestion="Inclua comparação, detalhe ampliado, gráfico, timeline ou uma pausa visual com função narrativa.",
            )
        ]
    return []
