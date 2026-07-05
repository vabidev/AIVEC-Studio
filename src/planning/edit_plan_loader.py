from __future__ import annotations

from pathlib import Path
from typing import Any

from ingest.manifest_builder import manifest_assets
from utils import AivecError, ROOT, load_json


def load_manifest(root: Path = ROOT) -> dict[str, Any]:
    payload = load_json(root / "project/generated/asset_manifest.json")
    assets = manifest_assets(payload)
    if not isinstance(payload, (dict, list)):
        raise AivecError("asset_manifest.json deve conter um objeto ou uma lista.")
    return payload if isinstance(payload, dict) else {"schema_version": 2, "assets": assets}


def load_edit_plan(root: Path = ROOT) -> dict[str, Any]:
    plan = load_json(root / "project/generated/edit_plan.json")
    if not isinstance(plan, dict):
        raise AivecError("edit_plan.json deve conter um objeto JSON.")
    if not isinstance(plan.get("scenes"), list):
        raise AivecError("edit_plan.json precisa conter a lista scenes.")
    return plan


def load_narration_segments(root: Path = ROOT) -> list[dict[str, Any]]:
    path = root / "project/generated/narration_segments.json"
    if not path.is_file():
        return []
    segments = load_json(path)
    if not isinstance(segments, list):
        raise AivecError("narration_segments.json deve conter uma lista.")
    return [item for item in segments if isinstance(item, dict)]


def asset_index(manifest: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {
        str(item.get("id")): item
        for item in manifest_assets(manifest)
        if item.get("id")
    }
