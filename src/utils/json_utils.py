from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .paths import AivecError


def load_json(path: Path, default: Any = ...) -> Any:
    try:
        with path.open("r", encoding="utf-8-sig") as handle:
            return json.load(handle)
    except FileNotFoundError as exc:
        if default is not ...:
            return default
        raise AivecError(f"Arquivo obrigatório ausente: {path}") from exc
    except json.JSONDecodeError as exc:
        raise AivecError(
            f"JSON inválido em {path}, linha {exc.lineno}, coluna {exc.colno}: {exc.msg}"
        ) from exc


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    temporary.replace(path)
