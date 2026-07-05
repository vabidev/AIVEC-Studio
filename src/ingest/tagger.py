from __future__ import annotations

import re
import unicodedata
from pathlib import Path
from typing import Any


VISUAL_ROLES = {
    "background",
    "title_card",
    "chapter_card",
    "screenshot",
    "diagram",
    "timeline",
    "warning",
    "comparison",
    "meme_reference",
    "texture",
    "b_roll",
    "logo_like_text",
    "placeholder",
}

IGNORED_TAGS = {
    "a",
    "an",
    "and",
    "asset",
    "audio",
    "da",
    "das",
    "de",
    "do",
    "dos",
    "e",
    "font",
    "fonts",
    "image",
    "images",
    "img",
    "input",
    "music",
    "narration",
    "project",
    "sfx",
    "the",
    "text",
    "video",
    "videos",
}


ROLE_HINTS = (
    ({"placeholder"}, "placeholder"),
    ({"title", "titulo", "capa"}, "title_card"),
    ({"chapter", "capitulo"}, "chapter_card"),
    ({"screenshot", "screen", "print", "captura"}, "screenshot"),
    ({"diagram", "diagrama", "flow", "fluxo", "schema"}, "diagram"),
    ({"timeline", "cronologia"}, "timeline"),
    ({"warning", "alert", "aviso", "security"}, "warning"),
    ({"comparison", "compare", "versus", "vs", "comparacao"}, "comparison"),
    ({"meme", "reaction"}, "meme_reference"),
    ({"texture", "textura", "pattern"}, "texture"),
    ({"broll", "footage"}, "b_roll"),
    ({"logo", "wordmark"}, "logo_like_text"),
    ({"background", "bg", "fundo", "wallpaper"}, "background"),
)


def normalize_token(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    ascii_value = normalized.encode("ascii", "ignore").decode("ascii").casefold()
    return re.sub(r"[^a-z0-9]+", "", ascii_value)


def tags_for(path: Path, root: Path, asset_type: str, metadata: dict[str, Any]) -> list[str]:
    relative = path.relative_to(root)
    pieces = list(relative.parent.parts[-3:]) + [path.stem]
    tags: list[str] = []
    for piece in pieces:
        for raw in re.split(r"[^\w]+", piece, flags=re.UNICODE):
            token = normalize_token(raw)
            if len(token) >= 2 and token not in IGNORED_TAGS and token not in tags:
                tags.append(token)
    for value in (asset_type, metadata.get("orientation")):
        if value and value not in tags:
            tags.append(str(value))
    return tags[:24]


def role_for(asset_type: str, tags: list[str]) -> str:
    if asset_type not in {"image", "video"}:
        return asset_type
    tag_set = set(tags)
    for hints, role in ROLE_HINTS:
        if hints & tag_set:
            return role
    return "b_roll" if asset_type == "video" else "background"
