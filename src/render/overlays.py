from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageOps

from captions import text_image
from utils import resolve_project_path


def xy(position: str, frame: tuple[int, int], item: tuple[int, int]) -> tuple[int, int]:
    width, height = frame
    item_width, item_height = item
    mx, my = round(width * 0.04), round(height * 0.05)
    mapping = {
        "top": ((width - item_width) // 2, my), "bottom": ((width - item_width) // 2, height - item_height - my),
        "left": (mx, (height - item_height) // 2), "right": (width - item_width - mx, (height - item_height) // 2),
        "top_left": (mx, my), "top_right": (width - item_width - mx, my),
        "bottom_left": (mx, height - item_height - my), "bottom_right": (width - item_width - mx, height - item_height - my),
    }
    return mapping.get(position, ((width - item_width) // 2, (height - item_height) // 2))


def overlay_clip(overlay: dict[str, Any], size: tuple[int, int], moviepy: dict[str, Any], root: Path, default_style: dict[str, Any]) -> Any | None:
    overlay_type = str(overlay.get("type", "text"))
    if overlay_type == "text":
        canvas_height = int(overlay.get("height", max(150, size[1] * 0.42)))
        settings = dict(default_style)
        settings.update({key: value for key, value in overlay.items() if key in settings or key.startswith("font")})
        settings["color"] = overlay.get("color", settings.get("color", "#FFFFFF"))
        settings["font_size"] = overlay.get("font_size", settings.get("font_size", 64))
        image = text_image(str(overlay.get("text", "")), (size[0], canvas_height), settings, root)
    elif overlay_type == "image":
        path = resolve_project_path(str(overlay.get("path", "")), root)
        if not path.is_file():
            return None
        with Image.open(path) as opened:
            image = ImageOps.exif_transpose(opened).convert("RGBA")
        target_width = int(overlay.get("width", image.width))
        target_height = int(overlay.get("height", round(image.height * target_width / image.width)))
        image = image.resize((target_width, target_height), Image.Resampling.LANCZOS)
    elif overlay_type in {"rectangle", "circle", "marker"}:
        item_width, item_height = int(overlay.get("width", size[0] * 0.42)), int(overlay.get("height", size[1] * 0.18))
        image = Image.new("RGBA", (item_width, item_height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        color = ImageColor.getcolor(str(overlay.get("color", "#FFD400AA")), "RGBA")
        stroke = max(2, int(overlay.get("stroke_width", 6)))
        if overlay_type == "rectangle":
            draw.rounded_rectangle((stroke, stroke, item_width - stroke, item_height - stroke), radius=18, fill=color)
        else:
            draw.ellipse((stroke, stroke, item_width - stroke, item_height - stroke), outline=color, width=stroke)
    else:
        return None
    clip = moviepy["ImageClip"](np.asarray(image))
    position = xy(str(overlay.get("position", "center")), size, image.size)
    return clip.with_position(position) if hasattr(clip, "with_position") else clip.set_position(position)
