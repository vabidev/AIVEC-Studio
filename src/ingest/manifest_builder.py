from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from utils import ROOT, load_json, project_relative, save_json

from .asset_scanner import ScannedAsset, scan_assets
from .metadata_extractor import extract_metadata
from .tagger import role_for, tags_for


ID_PREFIX = {
    "image": "img",
    "video": "vid",
    "narration": "narr",
    "music": "music",
    "sfx": "sfx",
    "text": "text",
    "font": "font",
}


def manifest_assets(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        return [item for item in payload if isinstance(item, dict)]
    if isinstance(payload, dict) and isinstance(payload.get("assets"), list):
        return [item for item in payload["assets"] if isinstance(item, dict)]
    return []


def _existing_ids(path: Path) -> dict[str, str]:
    if not path.is_file():
        return {}
    return {
        str(item.get("path", "")): str(item.get("id", ""))
        for item in manifest_assets(load_json(path, {}))
        if item.get("path") and item.get("id")
    }


def _next_id(asset_type: str, used: set[str]) -> str:
    prefix = ID_PREFIX[asset_type]
    index = 1
    while f"{prefix}_{index:04d}" in used:
        index += 1
    value = f"{prefix}_{index:04d}"
    used.add(value)
    return value


def _record(scanned: ScannedAsset, root: Path, asset_id: str) -> dict[str, Any]:
    metadata, note = extract_metadata(scanned.path, scanned.asset_type)
    tags = tags_for(scanned.path, root, scanned.asset_type, metadata)
    technical: dict[str, Any] = {}
    if scanned.asset_type in {"video", "narration", "music", "sfx"}:
        technical["duration"] = None
    if scanned.asset_type in {"image", "video"}:
        technical.update({"width": None, "height": None, "orientation": None})
    technical.update(metadata)
    return {
        "id": asset_id,
        "type": scanned.asset_type,
        "path": project_relative(scanned.path, root),
        "filename": scanned.path.name,
        "extension": scanned.path.suffix.casefold(),
        "size_bytes": scanned.path.stat().st_size,
        **technical,
        "tags": tags,
        "role": role_for(scanned.asset_type, tags),
        "safe_to_use": True,
        "notes": note,
    }


def build_manifest(root: Path = ROOT) -> dict[str, Any]:
    output = root / "project/generated/asset_manifest.json"
    old_ids = _existing_ids(output)
    scanned, ignored = scan_assets(root)
    used = set(old_ids.values())
    assets: list[dict[str, Any]] = []
    for item in scanned:
        relative = project_relative(item.path, root)
        asset_id = old_ids.get(relative) or _next_id(item.asset_type, used)
        used.add(asset_id)
        assets.append(_record(item, root, asset_id))
    assets.sort(key=lambda item: str(item["id"]))
    payload = {
        "schema_version": 2,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "asset_count": len(assets),
        "assets": assets,
        "ignored_files": ignored,
    }
    save_json(output, payload)
    return payload
