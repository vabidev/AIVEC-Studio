from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


SUPPORTED_EXTENSIONS: dict[str, set[str]] = {
    "image": {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"},
    "video": {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"},
    "narration": {".wav", ".mp3", ".m4a", ".aac", ".ogg", ".flac", ".opus"},
    "music": {".wav", ".mp3", ".m4a", ".aac", ".ogg", ".flac", ".opus"},
    "sfx": {".wav", ".mp3", ".m4a", ".aac", ".ogg", ".flac", ".opus"},
    "text": {".txt", ".md", ".json", ".csv"},
    "font": {".ttf", ".otf", ".woff", ".woff2"},
}


SCAN_LOCATIONS = (
    ("project/input/images", "image"),
    ("project/input/videos", "video"),
    ("project/input/audio/narration", "narration"),
    ("project/input/audio/music", "music"),
    ("project/input/audio/sfx", "sfx"),
    ("project/input/text", "text"),
    ("project/input/fonts", "font"),
)


@dataclass(frozen=True)
class ScannedAsset:
    path: Path
    asset_type: str
    source_folder: str


def scan_assets(root: Path) -> tuple[list[ScannedAsset], list[str]]:
    found: list[ScannedAsset] = []
    ignored: list[str] = []
    for relative, asset_type in SCAN_LOCATIONS:
        directory = root / relative
        if not directory.exists():
            continue
        for path in sorted(directory.rglob("*"), key=lambda item: item.as_posix().casefold()):
            if not path.is_file() or path.name.startswith("."):
                continue
            if asset_type == "narration" and (
                {"generated", "compiled"} & {part.casefold() for part in path.relative_to(directory).parts}
                or path.stem.casefold() == "narration_master"
                or re.fullmatch(r"seg_\d+", path.stem, re.IGNORECASE)
            ):
                continue
            if path.suffix.casefold() not in SUPPORTED_EXTENSIONS[asset_type]:
                ignored.append(path.relative_to(root).as_posix())
                continue
            found.append(ScannedAsset(path.resolve(), asset_type, relative))
    return found, ignored
