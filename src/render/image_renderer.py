from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageOps


def hex_color(value: str) -> tuple[int, int, int]:
    try:
        return tuple(int(channel) for channel in ImageColor.getcolor(value, "RGB"))
    except (ValueError, TypeError):
        return 0, 0, 0


def fit_image(path: Path, size: tuple[int, int], fit: str, background: str) -> Image.Image:
    with Image.open(path) as opened:
        source = ImageOps.exif_transpose(opened).convert("RGB")
    if fit == "contain":
        contained = ImageOps.contain(source, size, Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", size, hex_color(background))
        canvas.paste(contained, ((size[0] - contained.width) // 2, (size[1] - contained.height) // 2))
        return canvas
    return ImageOps.fit(source, size, Image.Resampling.LANCZOS, centering=(0.5, 0.5))


def placeholder_image(size: tuple[int, int], label: str = "ASSET NÃO ENCONTRADO") -> Image.Image:
    image = Image.new("RGB", size, (18, 24, 38))
    draw = ImageDraw.Draw(image)
    margin = max(24, min(size) // 12)
    draw.rounded_rectangle((margin, margin, size[0] - margin, size[1] - margin), radius=24, outline=(72, 90, 120), width=max(2, size[0] // 500))
    draw.line((margin, margin, size[0] - margin, size[1] - margin), fill=(42, 56, 78), width=max(2, size[0] // 400))
    draw.line((size[0] - margin, margin, margin, size[1] - margin), fill=(42, 56, 78), width=max(2, size[0] // 400))
    text = label[:80]
    box = draw.textbbox((0, 0), text)
    draw.rectangle((0, size[1] // 2 - 30, size[0], size[1] // 2 + 30), fill=(18, 24, 38))
    draw.text(((size[0] - (box[2] - box[0])) // 2, size[1] // 2 - (box[3] - box[1]) // 2), text, fill=(190, 205, 230))
    return image
