from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import Image, ImageOps

from utils import probe_media


def orientation(width: int | None, height: int | None) -> str | None:
    if not width or not height:
        return None
    ratio = width / height
    if 0.92 <= ratio <= 1.08:
        return "square"
    return "landscape" if ratio > 1 else "portrait"


def extract_metadata(path: Path, asset_type: str) -> tuple[dict[str, Any], str]:
    metadata: dict[str, Any] = {}
    note = ""
    if asset_type == "image":
        try:
            with Image.open(path) as opened:
                image = ImageOps.exif_transpose(opened)
                metadata["width"], metadata["height"] = image.size
        except (OSError, ValueError) as exc:
            note = f"Não foi possível ler a imagem: {exc}"
    elif asset_type in {"video", "narration", "music", "sfx"}:
        metadata.update(probe_media(path))
        if asset_type == "video" and not {"width", "height"}.issubset(metadata):
            note = "Metadados de vídeo indisponíveis; verifique o FFprobe."
        elif "duration" not in metadata:
            note = "Duração indisponível; verifique o FFprobe."
    media_orientation = orientation(metadata.get("width"), metadata.get("height"))
    if media_orientation:
        metadata["orientation"] = media_orientation
    return metadata, note
