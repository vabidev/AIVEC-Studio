from .ffmpeg_utils import find_executable, probe_media
from .json_utils import load_json, save_json
from .paths import (
    GENERATED_DIR,
    INPUT_DIR,
    PROJECT_DIR,
    ROOT,
    AivecError,
    ensure_directories,
    project_path,
    project_relative,
    resolve_project_path,
)


def clamp(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(maximum, value))


def parse_resolution(value: str) -> tuple[int, int]:
    import re

    match = re.fullmatch(r"\s*(\d{2,5})\s*x\s*(\d{2,5})\s*", str(value), re.I)
    if not match:
        raise AivecError(f"Resolução inválida: {value!r}. Use, por exemplo, 1920x1080.")
    width, height = int(match.group(1)), int(match.group(2))
    if width < 64 or height < 64 or width % 2 or height % 2:
        raise AivecError("A resolução deve ter dimensões pares e pelo menos 64x64.")
    return width, height


__all__ = [
    "AivecError",
    "GENERATED_DIR",
    "INPUT_DIR",
    "PROJECT_DIR",
    "ROOT",
    "clamp",
    "ensure_directories",
    "find_executable",
    "load_json",
    "parse_resolution",
    "probe_media",
    "project_path",
    "project_relative",
    "resolve_project_path",
    "save_json",
]
