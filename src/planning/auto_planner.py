from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import Any

from ingest.manifest_builder import manifest_assets
from ingest.tagger import normalize_token
from utils import AivecError, ROOT, load_json, save_json

from .edit_plan_loader import load_manifest


STOP_WORDS = {
    "a", "ao", "aos", "as", "com", "como", "da", "das", "de", "do", "dos",
    "e", "ela", "ele", "em", "essa", "esse", "esta", "este", "isso", "mas",
    "na", "nas", "no", "nos", "o", "os", "ou", "para", "por", "que", "se",
    "sem", "sua", "suas", "um", "uma", "voce",
}


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig").strip() if path.is_file() else ""


def split_script(text: str, max_words: int = 28) -> list[str]:
    text = re.sub(r"[ \t]+", " ", text.replace("\r", "")).strip()
    if not text:
        return []
    sentences = [
        item.strip()
        for item in re.split(r"(?<=[.!?…])\s+|\n+", text)
        if item.strip()
    ]
    result: list[str] = []
    for sentence in sentences:
        words = sentence.split()
        if len(words) <= max_words:
            result.append(sentence)
            continue
        chunks = [item.strip() for item in re.split(r"(?<=[,;:])\s+", sentence) if item.strip()]
        buffer: list[str] = []
        for chunk in chunks:
            chunk_words = chunk.split()
            if buffer and len(buffer) + len(chunk_words) > max_words:
                result.append(" ".join(buffer))
                buffer = []
            while len(chunk_words) > max_words:
                result.append(" ".join(chunk_words[:max_words]))
                chunk_words = chunk_words[max_words:]
            buffer.extend(chunk_words)
        if buffer:
            result.append(" ".join(buffer))
    return result


def short_caption(text: str, max_words: int = 7) -> str:
    # Não truncar conteúdo com reticências. A quebra visual é responsabilidade
    # do renderer; segmentos devem preservar a frase completa e editável.
    return text.strip()


def keywords(text: str) -> list[str]:
    result: list[str] = []
    for raw in re.split(r"[^\w]+", text, flags=re.UNICODE):
        token = normalize_token(raw)
        if len(token) >= 3 and token not in STOP_WORDS and token not in result:
            result.append(token)
    return result[:10]


def _scene_groups(sentences: list[str]) -> list[list[str]]:
    groups: list[list[str]] = []
    current: list[str] = []
    word_count = 0
    for sentence in sentences:
        words = len(sentence.split())
        if current and (len(current) >= 2 or word_count + words > 38):
            groups.append(current)
            current, word_count = [], 0
        current.append(sentence)
        word_count += words
    if current:
        groups.append(current)
    return groups


def _pick_asset(
    assets: list[dict[str, Any]], scene_tags: list[str], scene_index: int, used: Counter[str]
) -> dict[str, Any] | None:
    visuals = [item for item in assets if item.get("type") in {"image", "video"}]
    if not visuals:
        return None
    desired = "image" if scene_index % 2 == 0 else "video"
    scored: list[tuple[float, str, dict[str, Any]]] = []
    for item in visuals:
        overlap = len(set(scene_tags) & set(item.get("tags", [])))
        type_bonus = 2 if item.get("type") == desired else 0
        role_bonus = 1 if item.get("role") not in {"background", "b_roll"} else 0
        penalty = used[str(item.get("id"))] * 4
        scored.append((overlap * 10 + type_bonus + role_bonus - penalty, str(item.get("id")), item))
    scored.sort(key=lambda entry: (-entry[0], entry[1]))
    chosen = scored[0][2]
    used[str(chosen.get("id"))] += 1
    return chosen


def _goal(index: int, total: int) -> str:
    if index == 0:
        return "Gancho inicial"
    if index == total - 1:
        return "Fechamento e síntese"
    if index == 1:
        return "Contextualizar a promessa"
    return "Desenvolver a ideia com progressão"


def _title(text: str) -> str:
    first = next(iter(split_script(text, 18)), "Novo vídeo")
    words = first.strip(" .!?…").split()
    title = " ".join(words[:12])
    return title[:1].upper() + title[1:]


def _source_files(root: Path) -> list[str]:
    names = ("roteiro.txt", "captions.txt", "facts.txt", "notes.txt")
    return [
        f"project/input/text/{name}"
        for name in names
        if (root / "project/input/text" / name).is_file()
    ]


def create_auto_plan(root: Path = ROOT) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    text_dir = root / "project/input/text"
    script = read_text(text_dir / "roteiro.txt")
    facts = read_text(text_dir / "facts.txt")
    notes = read_text(text_dir / "notes.txt")
    if not script:
        script = facts or notes
    if not script:
        raise AivecError("Adicione texto em project/input/text/roteiro.txt antes do auto-plan.")
    captions = [line.strip() for line in read_text(text_dir / "captions.txt").splitlines() if line.strip()]
    manifest = load_manifest(root)
    assets = manifest_assets(manifest)
    brand = load_json(root / "project/channel/brand_bible.json", {})
    video = load_json(root / "project/config/video_settings.json", {})
    groups = _scene_groups(split_script(script))
    if not groups:
        raise AivecError("O roteiro não contém frases utilizáveis.")

    segments: list[dict[str, Any]] = []
    scenes: list[dict[str, Any]] = []
    used_assets: Counter[str] = Counter()
    motion_cycle = ("quick_zoom", "none", "pan_right", "slow_zoom_out", "pan_left", "slow_zoom_in")
    segment_number = 1
    for scene_index, group in enumerate(groups):
        scene_id = f"scene_{scene_index + 1:03d}"
        segment_ids: list[str] = []
        for sentence in group:
            segment_id = f"seg_{segment_number:03d}"
            explicit_caption = captions[segment_number - 1] if segment_number <= len(captions) else ""
            segments.append(
                {
                    "id": segment_id,
                    "scene_id": scene_id,
                    "text": sentence,
                    "caption": explicit_caption or short_caption(sentence),
                    "pause_after_ms": 260 if sentence.endswith(("!", "?", ".")) else 160,
                }
            )
            segment_ids.append(segment_id)
            segment_number += 1
        narration = " ".join(group)
        scene_tags = keywords(narration)
        chosen = _pick_asset(assets, scene_tags, scene_index, used_assets)
        if chosen:
            visual = {
                "mode": "asset_id",
                "asset_id": chosen["id"],
                "fallback_role": "background",
            }
            relation = sorted(set(scene_tags) & set(chosen.get("tags", [])))
            asset_reason = (
                f"Asset escolhido pelas tags: {', '.join(relation)}."
                if relation
                else "Asset de apoio escolhido como rascunho; revisar a relação com a narração."
            )
        else:
            visual = {"mode": "by_role", "role": "placeholder"}
            asset_reason = "Sem asset visual compatível; manter placeholder até a direção revisar."
        transition = "fade" if scene_index and scene_index % 4 == 0 else "hard_cut"
        scene: dict[str, Any] = {
            "id": scene_id,
            "goal": _goal(scene_index, len(groups)),
            "narration_segment_ids": segment_ids,
            "duration": "auto",
            "visual": visual,
            "caption": {"mode": "from_segments", "style": "impact" if scene_index == 0 else "default"},
            "motion": "none" if chosen and chosen.get("type") == "video" else motion_cycle[scene_index % len(motion_cycle)],
            "transition_in": "none" if scene_index == 0 else "hard_cut",
            "transition_out": transition,
            "overlays": [],
            "sfx": [],
            "editor_notes": {
                "emotion": "curiosity" if scene_index == 0 else "clarity",
                "pace": "fast" if scene_index == 0 else "medium",
                "visual_intensity": 2 if scene_index == 0 else 1,
                "reason": f"{_goal(scene_index, len(groups))}. {asset_reason}",
            },
        }
        if scene_index == 0:
            scene["overlays"] = [
                {
                    "type": "text",
                    "text": _title(script).upper(),
                    "at": 0.2,
                    "duration": 2.5,
                    "position": "center",
                }
            ]
        scenes.append(scene)

    music = next((item for item in assets if item.get("type") == "music"), None)
    format_name = str(video.get("format", "youtube_16_9"))
    plan: dict[str, Any] = {
        "schema_version": 2,
        "video_title": str(brand.get("working_title") or _title(script)),
        "format": format_name,
        "estimated_duration": "auto_from_narration",
        "source_texts": _source_files(root),
        "music": {
            "asset_id": music.get("id") if music else "",
            "volume": float(load_json(root / "project/config/style_settings.json", {}).get("audio", {}).get("music_volume", 0.16)),
            "loop": True,
        },
        "scenes": scenes,
    }
    save_json(root / "project/generated/narration_segments.json", segments)
    save_json(root / "project/generated/edit_plan.json", plan)
    return plan, segments


def ensure_narration_segments(root: Path = ROOT) -> list[dict[str, Any]]:
    path = root / "project/generated/narration_segments.json"
    if path.is_file():
        data = load_json(path)
        if isinstance(data, list) and data:
            return [item for item in data if isinstance(item, dict)]
    _, segments = create_auto_plan(root)
    return segments
