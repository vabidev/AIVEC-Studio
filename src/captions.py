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
    names = ["arial.ttf", "Arial.ttf", "DejaVuSans-Bold.ttf"]
    directories = [
        root / "project/assets/fonts",
        Path("C:/Windows/Fonts"),
        Path("/usr/share/fonts/truetype/dejavu"),
        Path("/system/fonts"),
    ]
    for directory in directories:
        for name in names:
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


def wrap_words(draw: ImageDraw.ImageDraw, text: str, font: Any, max_width: int) -> list[list[str]]:
    paragraphs = text.replace("\r", "").split("\n")
    lines: list[list[str]] = []
    for paragraph in paragraphs:
        words = paragraph.split()
        current: list[str] = []
        for word in words:
            trial = " ".join(current + [word])
            if current and draw.textbbox((0, 0), trial, font=font, stroke_width=0)[2] > max_width:
                lines.append(current)
                current = [word]
            else:
                current.append(word)
        lines.append(current or [""])
    return lines


def text_image(
    text: str,
    canvas_size: tuple[int, int],
    settings: dict[str, Any],
    root: Path = ROOT,
    highlight_words: list[str] | None = None,
) -> Image.Image:
    width, height = canvas_size
    scale = clamp(width / 1920.0, 0.45, 1.5)
    font_size = max(18, round(float(settings.get("font_size", 64)) * scale))
    font = load_font(str(settings.get("font", "Arial")), font_size, root)
    max_width = int(width * float(settings.get("max_width_percent", 0.84)))
    scratch = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(scratch)
    lines = wrap_words(draw, text, font, max_width)
    spacing = max(2, round(float(settings.get("line_spacing", 10)) * scale))
    stroke = max(0, round(float(settings.get("stroke_width", 3)) * scale))
    color = _rgba(str(settings.get("color", "#FFFFFF")))
    highlight = _rgba(str(settings.get("highlight_color", "#FFD400")))
    stroke_color = _rgba(str(settings.get("stroke_color", "#000000")))
    normalized_highlights = {word.casefold().strip(".,!?;:") for word in (highlight_words or [])}
    if not normalized_highlights and settings.get("highlight_keywords", False):
        normalized_highlights = {
            word.casefold().strip(".,!?;:")
            for word in text.split()
            if (word.isupper() and len(word) > 2) or any(character.isdigit() for character in word)
        }
    line_height = draw.textbbox((0, 0), "Ágj", font=font, stroke_width=stroke)[3]
    total_height = len(lines) * line_height + (len(lines) - 1) * spacing
    y = max(stroke + 3, (height - total_height) // 2)
    for words in lines:
        widths = [draw.textlength(word, font=font) for word in words]
        space_width = draw.textlength(" ", font=font)
        line_width = sum(widths) + max(0, len(words) - 1) * space_width
        x = (width - line_width) / 2
        for word, word_width in zip(words, widths):
            clean = word.casefold().strip(".,!?;:")
            word_color = highlight if clean in normalized_highlights else color
            if settings.get("shadow", False):
                shadow_offset = max(1, round(3 * scale))
                draw.text(
                    (x + shadow_offset, y + shadow_offset),
                    word,
                    font=font,
                    fill=_rgba(str(settings.get("shadow_color", "#000000AA")), "#000000AA"),
                    stroke_width=stroke,
                    stroke_fill=_rgba(str(settings.get("shadow_color", "#000000AA")), "#000000AA"),
                )
            draw.text(
                (x, y),
                word,
                font=font,
                fill=word_color,
                stroke_width=stroke,
                stroke_fill=stroke_color,
            )
            x += word_width + space_width
        y += line_height + spacing
    return scratch


def caption_position(position: str, frame: tuple[int, int], image_height: int) -> tuple[str, int]:
    _, height = frame
    margin = max(24, round(height * 0.055))
    if position == "top":
        return "center", margin
    if position == "center":
        return "center", max(0, (height - image_height) // 2)
    return "center", max(0, height - image_height - margin)
