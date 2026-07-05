from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable

from PIL import Image, ImageColor, ImageDraw, ImageFont

from utils import ROOT, clamp, resolve_project_path


def _font_candidates(font: str, root: Path) -> Iterable[Path | str]:
    if font:
        resolved = resolve_project_path(font, root)
        if resolved.is_file():
            yield resolved
        yield font
    for directory in (root / "project/input/fonts", Path("C:/Windows/Fonts"), Path("/usr/share/fonts/truetype/dejavu"), Path("/system/fonts")):
        for name in ("arial.ttf", "Arial.ttf", "DejaVuSans-Bold.ttf"):
            yield directory / name


def load_font(font: str, size: int, root: Path = ROOT) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in _font_candidates(font, root):
        try:
            return ImageFont.truetype(str(candidate), size=size)
        except (OSError, ValueError):
            continue
    return ImageFont.load_default()


def _rgba(value: str, default: str = "#FFFFFF") -> tuple[int, int, int, int]:
    try:
        color = ImageColor.getcolor(str(value), "RGBA")
        return color if len(color) == 4 else (*color, 255)
    except (ValueError, TypeError):
        return ImageColor.getcolor(default, "RGBA")


def text_image(text: str, canvas_size: tuple[int, int], settings: dict[str, Any], root: Path = ROOT, highlight_words: list[str] | None = None) -> Image.Image:
    width, height = canvas_size
    scale = clamp(width / 1920.0, 0.45, 1.5)
    font_size = max(18, round(float(settings.get("font_size", 64)) * scale))
    font = load_font(str(settings.get("font", "Arial")), font_size, root)
    max_width = int(width * float(settings.get("max_width_percent", 0.84)))
    canvas = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    lines: list[list[str]] = []
    for paragraph in text.replace("\r", "").split("\n"):
        current: list[str] = []
        for word in paragraph.split():
            trial = " ".join(current + [word])
            if current and draw.textbbox((0, 0), trial, font=font)[2] > max_width:
                lines.append(current)
                current = [word]
            else:
                current.append(word)
        lines.append(current or [""])
    spacing = max(2, round(float(settings.get("line_spacing", 10)) * scale))
    stroke = max(0, round(float(settings.get("stroke_width", 3)) * scale))
    color, highlight = _rgba(str(settings.get("color", "#FFFFFF"))), _rgba(str(settings.get("highlight_color", "#FFD400")))
    stroke_color = _rgba(str(settings.get("stroke_color", "#000000")))
    highlights = {word.casefold().strip(".,!?;:") for word in (highlight_words or [])}
    if not highlights and settings.get("highlight_keywords", False):
        highlights = {word.casefold().strip(".,!?;:") for word in text.split() if (word.isupper() and len(word) > 2) or any(char.isdigit() for char in word)}
    line_height = draw.textbbox((0, 0), "Ágj", font=font, stroke_width=stroke)[3]
    y = max(stroke + 3, (height - (len(lines) * line_height + (len(lines) - 1) * spacing)) // 2)
    for words in lines:
        widths = [draw.textlength(word, font=font) for word in words]
        space = draw.textlength(" ", font=font)
        x = (width - sum(widths) - max(0, len(words) - 1) * space) / 2
        for word, word_width in zip(words, widths):
            if settings.get("shadow", False):
                offset = max(1, round(3 * scale))
                draw.text((x + offset, y + offset), word, font=font, fill=_rgba(str(settings.get("shadow_color", "#000000AA")), "#000000AA"), stroke_width=stroke)
            draw.text((x, y), word, font=font, fill=highlight if word.casefold().strip(".,!?;:") in highlights else color, stroke_width=stroke, stroke_fill=stroke_color)
            x += word_width + space
        y += line_height + spacing
    return canvas


def caption_position(position: str, frame: tuple[int, int], image_height: int) -> tuple[str, int]:
    height = frame[1]
    margin = max(24, round(height * 0.055))
    if position == "top":
        return "center", margin
    if position == "center":
        return "center", max(0, (height - image_height) // 2)
    return "center", max(0, height - image_height - margin)


def srt_timestamp(seconds: float) -> str:
    milliseconds = max(0, round(seconds * 1000))
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    whole, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02d}:{minutes:02d}:{whole:02d},{milliseconds:03d}"


def write_srt(entries: list[dict[str, Any]], path: Path) -> None:
    blocks = [f"{index}\n{srt_timestamp(float(item['start']))} --> {srt_timestamp(float(item['end']))}\n{str(item['text']).strip()}" for index, item in enumerate(entries, 1)]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n\n".join(blocks) + ("\n" if blocks else ""), encoding="utf-8")


def _ass_timestamp(seconds: float) -> str:
    centiseconds = max(0, round(seconds * 100))
    hours, centiseconds = divmod(centiseconds, 360_000)
    minutes, centiseconds = divmod(centiseconds, 6_000)
    whole, centiseconds = divmod(centiseconds, 100)
    return f"{hours:d}:{minutes:02d}:{whole:02d}.{centiseconds:02d}"


def _ass_color(value: str, alpha: str = "00") -> str:
    raw = value.lstrip("#")
    if len(raw) == 8:
        raw, alpha_hex = raw[:6], raw[6:]
        alpha = f"{255 - int(alpha_hex, 16):02X}"
    if len(raw) != 6:
        raw = "FFFFFF"
    return f"&H{alpha}{raw[4:6]}{raw[2:4]}{raw[0:2]}"


def write_ass(entries: list[dict[str, Any]], path: Path, style: dict[str, Any], resolution: tuple[int, int]) -> None:
    width, height = resolution
    alignment = {"top": 8, "center": 5, "bottom": 2}.get(style.get("position", "bottom"), 2)
    font = Path(str(style.get("font", "Arial"))).stem
    header = f"[Script Info]\nScriptType: v4.00+\nPlayResX: {width}\nPlayResY: {height}\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Default,{font},{int(style.get('font_size', 64))},{_ass_color(str(style.get('color', '#FFFFFF')))},{_ass_color(str(style.get('highlight_color', '#FFD400')))},{_ass_color(str(style.get('stroke_color', '#000000')))},&H80000000,-1,0,0,0,100,100,0,0,1,{int(style.get('stroke_width', 3))},1,{alignment},70,70,55,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    lines = [header]
    for item in entries:
        text = str(item["text"]).replace("\\", r"\\").replace("{", r"\{").replace("}", r"\}").replace("\n", r"\N")
        lines.append(f"Dialogue: 0,{_ass_timestamp(float(item['start']))},{_ass_timestamp(float(item['end']))},Default,,0,0,0,,{text}\n")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(lines), encoding="utf-8-sig")
