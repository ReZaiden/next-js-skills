#!/usr/bin/env python3
"""Generate PWA icons, maskable icon, favicon, dual-theme logos, and 1200x630 OG image."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

try:
    from PIL import Image
except ImportError:
    print("Pillow is required: pip install pillow", file=sys.stderr)
    sys.exit(1)

PWA_SIZES = (48, 72, 96, 128, 144, 152, 192, 384, 512)


def parse_rgb(value: str) -> tuple[int, int, int]:
    cleaned = value.strip().lstrip("#")
    if len(cleaned) != 6:
        raise ValueError(f"Expected 6-digit hex color, got {value!r}")
    return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))


def recolor_rgba(img: Image.Image, target_rgb: tuple[int, int, int]) -> Image.Image:
    """Recolor an RGBA image to target_rgb while preserving exact alpha antialiasing."""
    rgba = img.convert("RGBA")
    _, _, _, alpha = rgba.split()
    return Image.merge(
        "RGBA",
        (
            Image.new("L", rgba.size, target_rgb[0]),
            Image.new("L", rgba.size, target_rgb[1]),
            Image.new("L", rgba.size, target_rgb[2]),
            alpha,
        ),
    )


def make_square_icon(
    emblem: Image.Image,
    size: int,
    bg_rgb: tuple[int, int, int],
    padding_ratio: float,
) -> Image.Image:
    canvas = Image.new("RGBA", (size, size), (*bg_rgb, 255))
    inner = int(size * (1.0 - 2 * padding_ratio))
    resized = emblem.resize((inner, inner), Image.Resampling.LANCZOS)
    offset = (size - inner) // 2
    canvas.paste(resized, (offset, offset), resized)
    return canvas


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate PWA icons, theme logos, and OG card.")
    parser.add_argument("--icon", required=True, help="Path to transparent PNG brand icon/emblem")
    parser.add_argument("--wordmark", help="Optional path to transparent PNG wordmark")
    parser.add_argument("--bg-color", default="#651326", help="Hex background color for PWA icons & OG card")
    parser.add_argument("--dark-accent", default="#D4627A", help="Hex primary color for dark-mode logos")
    parser.add_argument("--light-accent", default="#651326", help="Hex primary color for light-mode logos")
    parser.add_argument("--out", default="public", help="Output public/ directory")
    args = parser.parse_args()

    out_dir = Path(args.out)
    icons_dir = out_dir / "icons"
    icons_dir.mkdir(parents=True, exist_ok=True)

    bg_rgb = parse_rgb(args.bg_color)
    dark_rgb = parse_rgb(args.dark_accent)
    light_rgb = parse_rgb(args.light_accent)
    white_rgb = (255, 255, 255)

    icon_src = Image.open(args.icon).convert("RGBA")
    icon_white = recolor_rgba(icon_src, white_rgb)

    # 1. Dual-theme logos
    recolor_rgba(icon_src, light_rgb).save(out_dir / "logo.png", "PNG")
    recolor_rgba(icon_src, dark_rgb).save(out_dir / "logo-dark.png", "PNG")

    # 2. Standard & maskable PWA icons
    for size in PWA_SIZES:
        make_square_icon(icon_white, size, bg_rgb, padding_ratio=0.14).save(
            icons_dir / f"icon-{size}x{size}.png", "PNG", optimize=True
        )
    make_square_icon(icon_white, 512, bg_rgb, padding_ratio=0.22).save(
        icons_dir / "icon-maskable-512x512.png", "PNG", optimize=True
    )

    # 3. Apple touch icon & favicons
    apple_icon = make_square_icon(icon_white, 180, bg_rgb, padding_ratio=0.14)
    apple_icon.save(out_dir / "apple-touch-icon.png", "PNG", optimize=True)
    apple_icon.save(icons_dir / "apple-touch-icon.png", "PNG", optimize=True)

    fav32 = make_square_icon(icon_white, 32, bg_rgb, padding_ratio=0.12)
    fav32.save(out_dir / "favicon.png", "PNG", optimize=True)
    fav32.save(out_dir / "favicon.ico", format="ICO", sizes=[(16, 16), (32, 32)])

    # 4. Wordmarks & OpenGraph 1200x630
    og_canvas = Image.new("RGB", (1200, 630), bg_rgb)
    emblem_size = 220
    emblem_resized = icon_white.resize((emblem_size, emblem_size), Image.Resampling.LANCZOS)

    if args.wordmark:
        wm_src = Image.open(args.wordmark).convert("RGBA")
        recolor_rgba(wm_src, light_rgb).save(out_dir / "logo-wordmark.png", "PNG")
        recolor_rgba(wm_src, dark_rgb).save(out_dir / "logo-wordmark-dark.png", "PNG")

        wm_white = recolor_rgba(wm_src, white_rgb)
        wm_w = 520
        wm_h = max(1, int(wm_src.height * (wm_w / wm_src.width)))
        wm_resized = wm_white.resize((wm_w, wm_h), Image.Resampling.LANCZOS)

        emblem_y = max(60, (630 - (emblem_size + 36 + wm_h)) // 2)
        og_canvas.paste(emblem_resized, ((1200 - emblem_size) // 2, emblem_y), emblem_resized)
        og_canvas.paste(wm_resized, ((1200 - wm_w) // 2, emblem_y + emblem_size + 36), wm_resized)
    else:
        og_canvas.paste(emblem_resized, ((1200 - emblem_size) // 2, (630 - emblem_size) // 2), emblem_resized)

    og_canvas.save(out_dir / "og-image.png", "PNG", optimize=True)
    print(f"Generated PWA icons, theme logos, favicons, and og-image.png in {out_dir}")


if __name__ == "__main__":
    main()
