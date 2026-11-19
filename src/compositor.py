import io
import re

import resvg_py
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from src.paths import FONT_FAMILY, get_font_path

FIXED_SCALE = 2
SVG_CORNER_RADIUS_PX = 8
WINDOW_CORNER_RADIUS_PX = SVG_CORNER_RADIUS_PX * FIXED_SCALE + 1
SHADOW_BLUR_PX = 28
SHADOW_OFFSET_Y_PX = 18
SHADOW_ALPHA = 135

HEX_COLOR_PATTERN = re.compile(r"^#(?:[0-9a-fA-F]{3}){1,2}$")


def parse_hex_color(hex_color: str) -> tuple[int, int, int, int]:
    if not HEX_COLOR_PATTERN.fullmatch(hex_color):
        raise ValueError(f"Invalid HEX color: {hex_color!r}")

    raw = hex_color[1:]
    if len(raw) == 3:
        raw = "".join(ch * 2 for ch in raw)

    return (
        int(raw[0:2], 16),
        int(raw[2:4], 16),
        int(raw[4:6], 16),
        255,
    )


def rasterize_svg(svg_content: str) -> Image.Image:
    font_path = get_font_path()
    png_bytes = resvg_py.svg_to_bytes(
        svg_string=svg_content,
        zoom=float(FIXED_SCALE),
        skip_system_fonts=True,
        font_files=[str(font_path)],
        font_family=FONT_FAMILY,
        monospace_family=FONT_FAMILY,
    )
    img = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    bbox = img.getbbox()
    if bbox is not None:
        img = img.crop(bbox)
    return img


def apply_rounded_corners(img: Image.Image, radius: int) -> Image.Image:
    if radius <= 0:
        return img

    width, height = img.size
    supersample = 4
    mask_large = Image.new("L", (width * supersample, height * supersample), 0)
    draw = ImageDraw.Draw(mask_large)
    draw.rounded_rectangle(
        (0, 0, width * supersample - 1, height * supersample - 1),
        radius=radius * supersample,
        fill=255,
    )
    mask = mask_large.resize((width, height), Image.Resampling.LANCZOS)

    result = img.copy()
    result.putalpha(ImageChops.darker(result.getchannel("A"), mask))
    return result


def _create_shadow_layer(
    canvas_size: tuple[int, int],
    window_size: tuple[int, int],
    padding_px: int,
    corner_radius: int,
) -> Image.Image:
    win_w, win_h = window_size
    blur_radius = min(SHADOW_BLUR_PX, max(padding_px // 3, 1))
    offset_y = min(SHADOW_OFFSET_Y_PX, max(padding_px - blur_radius * 2, 0))

    shadow = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(shadow)
    draw.rounded_rectangle(
        (
            padding_px,
            padding_px + offset_y,
            padding_px + win_w - 1,
            padding_px + offset_y + win_h - 1,
        ),
        radius=corner_radius,
        fill=(0, 0, 0, SHADOW_ALPHA),
    )
    return shadow.filter(ImageFilter.GaussianBlur(radius=blur_radius))


def compose_png(svg_content: str, bg_hex: str, padding: int) -> Image.Image:
    if padding < 0:
        raise ValueError("Padding must be non-negative")

    bg_rgba = parse_hex_color(bg_hex)
    window_img = apply_rounded_corners(
        rasterize_svg(svg_content),
        WINDOW_CORNER_RADIUS_PX,
    )

    win_w, win_h = window_img.size
    padding_px = padding * FIXED_SCALE
    canvas_size = (win_w + padding_px * 2, win_h + padding_px * 2)

    canvas = Image.new("RGBA", canvas_size, bg_rgba)
    if padding_px > 0:
        shadow_layer = _create_shadow_layer(
            canvas_size,
            (win_w, win_h),
            padding_px,
            WINDOW_CORNER_RADIUS_PX,
        )
        canvas = Image.alpha_composite(canvas, shadow_layer)

    canvas.alpha_composite(window_img, dest=(padding_px, padding_px))
    return canvas.convert("RGB")
