from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
PROJECT_DIR = ROOT / "project"


class AivecError(RuntimeError):
    """Erro esperado e apresentável ao usuário."""


def load_json(path: Path) -> Any:
    try:
        with path.open("r", encoding="utf-8-sig") as handle:
            return json.load(handle)
    except FileNotFoundError as exc:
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


def parse_resolution(value: str) -> tuple[int, int]:
    match = re.fullmatch(r"\s*(\d{2,5})\s*x\s*(\d{2,5})\s*", str(value), re.I)
    if not match:
        raise AivecError(f"Resolução inválida: {value!r}. Use, por exemplo, 1920x1080.")
    width, height = int(match.group(1)), int(match.group(2))
    if width < 64 or height < 64 or width % 2 or height % 2:
        raise AivecError("A resolução deve ter dimensões pares e pelo menos 64x64.")
    return width, height


def resolve_project_path(value: str | Path, root: Path = ROOT) -> Path:
    raw = Path(value).expanduser()
    if raw.is_absolute():
        return raw.resolve()
    normalized = str(value).replace("\\", "/")
    if normalized.startswith("project/"):
        return (root / normalized).resolve()
    return (root / "project" / normalized).resolve()


def project_relative(path: Path, root: Path = ROOT) -> str:
    resolved = path.resolve()
    try:
        return resolved.relative_to(root / "project").as_posix()
    except ValueError:
        return resolved.as_posix()


def find_executable(name_or_path: str) -> str | None:
    candidate = Path(name_or_path).expanduser()
    if candidate.is_file():
        return str(candidate.resolve())
    found = shutil.which(name_or_path)
    if found:
        return found
    if name_or_path.lower() in {"ffmpeg", "ffmpeg.exe"}:
        try:
            import imageio_ffmpeg

            return imageio_ffmpeg.get_ffmpeg_exe()
        except (ImportError, RuntimeError, OSError):
            return None
    return None


def ensure_directories(root: Path = ROOT) -> None:
    paths = [
        "project/assets/images",
        "project/assets/videos",
        "project/assets/audio",
        "project/assets/generated_voice",
        "project/assets/music",
        "project/assets/sfx",
        "project/assets/fonts",
        "project/assets/voices",
        "project/subtitles",
        "project/output/logs",
    ]
    for relative in paths:
        (root / relative).mkdir(parents=True, exist_ok=True)


def clamp(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(maximum, value))
