from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .json_utils import save_json
from .paths import ROOT


def log_command(command: str, status: str, details: dict[str, Any], root: Path = ROOT) -> None:
    save_json(
        root / "project/output/logs/last_run.json",
        {
            "command": command,
            "status": status,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            **details,
        },
    )
