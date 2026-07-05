from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PROJECT_DIR = ROOT / "project"
INPUT_DIR = PROJECT_DIR / "input"
GENERATED_DIR = PROJECT_DIR / "generated"


class AivecError(RuntimeError):
    """Erro esperado, seguro e apresentável na linha de comando."""


REQUIRED_DIRECTORIES = (
    "project/channel",
    "project/config",
    "project/input/images",
    "project/input/videos",
    "project/input/audio/narration",
    "project/input/audio/music",
    "project/input/audio/sfx",
    "project/input/text",
    "project/input/fonts",
    "project/generated",
    "project/output/logs",
)


def ensure_directories(root: Path = ROOT) -> None:
    for relative in REQUIRED_DIRECTORIES:
        (root / relative).mkdir(parents=True, exist_ok=True)


def resolve_project_path(value: str | Path, root: Path = ROOT) -> Path:
    raw = Path(str(value).replace("\\", "/")).expanduser()
    if raw.is_absolute():
        return raw.resolve()
    if raw.parts and raw.parts[0].casefold() == "project":
        return (root / raw).resolve()
    return (root / "project" / raw).resolve()


def project_path(relative: str | Path, root: Path = ROOT) -> Path:
    return resolve_project_path(relative, root)


def project_relative(path: Path, root: Path = ROOT) -> str:
    resolved = path.resolve()
    try:
        return resolved.relative_to(root).as_posix()
    except ValueError:
        return resolved.as_posix()
