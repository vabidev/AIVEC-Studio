from __future__ import annotations

from pathlib import Path
from typing import Any


def srt_timestamp(seconds: float) -> str:
    milliseconds = max(0, round(seconds * 1000))
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    whole_seconds, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02d}:{minutes:02d}:{whole_seconds:02d},{milliseconds:03d}"


def ass_timestamp(seconds: float) -> str:
    centiseconds = max(0, round(seconds * 100))
    hours, centiseconds = divmod(centiseconds, 360_000)
    minutes, centiseconds = divmod(centiseconds, 6_000)
    whole_seconds, centiseconds = divmod(centiseconds, 100)
    return f"{hours:d}:{minutes:02d}:{whole_seconds:02d}.{centiseconds:02d}"


def write_srt(entries: list[dict[str, Any]], path: Path) -> None:
    blocks = []
    for index, entry in enumerate(entries, 1):
        blocks.append(
            f"{index}\n{srt_timestamp(float(entry['start']))} --> {srt_timestamp(float(entry['end']))}\n"
            f"{str(entry['text']).strip()}"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n\n".join(blocks) + ("\n" if blocks else ""), encoding="utf-8")


def _ass_color(value: str, alpha: str = "00") -> str:
    raw = value.lstrip("#")
    if len(raw) == 8:
        raw, alpha_hex = raw[:6], raw[6:]
        alpha = f"{255 - int(alpha_hex, 16):02X}"
    if len(raw) != 6:
        raw = "FFFFFF"
    red, green, blue = raw[0:2], raw[2:4], raw[4:6]
    return f"&H{alpha}{blue}{green}{red}"


def write_ass(
    entries: list[dict[str, Any]], path: Path, style: dict[str, Any], resolution: tuple[int, int]
) -> None:
    width, height = resolution
    position = style.get("position", "bottom")
    alignment = {"top": 8, "center": 5, "bottom": 2}.get(position, 2)
    font = Path(str(style.get("font", "Arial"))).stem
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{font},{int(style.get('font_size', 64))},{_ass_color(str(style.get('color', '#FFFFFF')))},{_ass_color(str(style.get('highlight_color', '#FFD400')))},{_ass_color(str(style.get('stroke_color', '#000000')))},&H80000000,-1,0,0,0,100,100,0,0,1,{int(style.get('stroke_width', 3))},1,{alignment},70,70,55,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]
    for entry in entries:
        text = str(entry["text"]).replace("\\", r"\\").replace("{", r"\{").replace("}", r"\}").replace("\n", r"\N")
        lines.append(
            f"Dialogue: 0,{ass_timestamp(float(entry['start']))},{ass_timestamp(float(entry['end']))},Default,,0,0,0,,{text}\n"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(lines), encoding="utf-8-sig")

