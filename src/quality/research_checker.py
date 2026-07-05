from __future__ import annotations

from pathlib import Path

from utils import ROOT

from .anti_generic_checker import QualityWarning


def check_research_inputs(root: Path = ROOT) -> list[QualityWarning]:
    facts = root / "project/input/text/facts.txt"
    if facts.is_file() and facts.read_text(encoding="utf-8-sig").strip():
        return []
    return [QualityWarning("research.no_facts", "facts.txt está vazio ou ausente.", suggestion="Para vídeos factuais, registre fatos e fontes verificadas antes do render.")]
