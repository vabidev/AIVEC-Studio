"""Compatibility bridge to the V2 segment synchronizer."""

from pathlib import Path
from typing import Any

from captions.caption_sync import sync_project
from utils import ROOT, resolve_project_path


def build_timeline(root: Path = ROOT) -> tuple[list[dict[str, Any]], Path | None]:
    entries, timeline = sync_project(root)
    master_value = str(timeline.get("narration_master", ""))
    return entries, resolve_project_path(master_value, root) if master_value else None
