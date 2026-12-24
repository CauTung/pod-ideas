#!/usr/bin/env python3
"""Aspect-ratio-agnostic, Git-friendly Seller showcase & comparison sheet builder.

Built to prevent Git bloat from 5-7 MB lossless PNG comparison boards while
supporting every POD carrier (4:5 shirts, 1.6:1 metal wallet cards, 1:1 plaques,
ornaments, mugs, 2x2 or 5x2 PSD render showcases):
  - Auto-infers tile aspect ratio from the first input image (or honors --ratio W:H).
  - Defaults to high-quality JPEG (quality=91, subsampling=0) when output ends in
    .jpg/.jpeg (typically 5-8x smaller than PNG with identical visual sharpness).
  - Supports PNG when lossless alpha or pixel-exact inspection is explicitly needed.
  - Supports optional title, subtitle, per-tile labels, dark/light studio framing,
    and automatic last-row centering.
"""

from __future__ import annotations

import argparse
import math
import os
import re
import sys
from pathlib import Path
from typing import List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont


IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
DEFAULT_BOLD_FONTS = [
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
    r"C:\Windows\Fonts\bahnschrift.ttf",
    r"C:\Windows\Fonts\calibrib.ttf",
]
DEFAULT_REGULAR_FONTS = [
    r"C:\Windows\Fonts\segoeui.ttf",
    r"C:\Windows\Fonts\arial.ttf",
    r"C:\Windows\Fonts\calibri.ttf",
]


def configure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconf = getattr(stream, "reconfigure", None)
        if callable(reconf):
            try:
                reconf(encoding="utf-8", errors="replace")
            except Exception:
                pass


def natural_sort_key(path: Path) -> List[object]:
    return [int(tok) if tok.isdigit() else tok.lower() for tok in re.split(r"(\d+)", path.name)]


def parse_ratio(spec: str) -> Optional[Tuple[float, float]]:
    if spec.strip().lower() == "auto":
        return None
    parts = spec.split(":")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError(f"Invalid ratio '{spec}', expected 'auto' or 'W:H' (e.g. 16:10, 4:5)")
    rw, rh = float(parts[0].strip()), float(parts[1].strip())
    if rw <= 0 or rh <= 0:
        raise argparse.ArgumentTypeError(f"Ratio values must be positive: '{spec}'")
    return rw, rh


def resolve_font(candidates: List[str], size: int) -> ImageFont.ImageFont:
    for fp in candidates:
        if os.path.isfile(fp):
            try:
                return ImageFont.truetype(fp, size)
            except OSError:
                continue
    return ImageFont.load_default()


def humanize_stem(stem: str) -> str:
    parts = [p for p in re.split(r"[_\-\s]+", stem) if p]
    return " ".join(p.capitalize() if not p.isupper() else p for p in parts) or stem


def choose_grid_cols(count: int, explicit_cols: Optional[int]) -> int:
    if explicit_cols is not None and explicit_cols > 0:
        return explicit_cols
    if count <= 1:
        return 1
    if count <= 4:
        return 2
    if count <= 6:
        return 3
    if count == 10:
        return 5
    return int(math.ceil(math.sqrt(count)))


def to_rgb_over_bg(im: Image.Image, bg_rgb: Tuple[int, int, int]) -> Image.Image:
    if im.mode == "RGB":
        return im.copy()
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        rgba = im.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (*bg_rgb, 255))
        return Image.alpha_composite(bg, rgba).convert("RGB")
    return im.convert("RGB")


def save_sheet_image(canvas: Image.Image, out_path: Path, quality: int = 91) -> str:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ext = out_path.suffix.lower()
    if ext in (".jpg", ".jpeg"):
        canvas.save(out_path, "JPEG", quality=quality, optimize=True, progressive=True, subsampling=0)
        return f"JPEG(q={quality})"
    if ext == ".webp":
        canvas.save(out_path, "WEBP", quality=quality, method=6)
        return f"WEBP(q={quality})"
    canvas.save(out_path, "PNG", optimize=True)
    return "PNG"


def build_showcase_sheet(
    inputs: List[Path],
    labels: List[str],
    out_path: Path,
    ratio: Optional[Tuple[float, float]] = None,
    title: Optional[str] = None,
    subtitle: Optional[str] = None,
    cols: Optional[int] = None,
    tile_width: int = 860,
    theme: str = "dark",
    show_badges: bool = True,
    quality: int = 91,
) -> Path:
    if not inputs:
        raise ValueError("Cannot build showcase sheet with zero input images.")

    if theme == "light":
        bg_col = (244, 245, 247)
        card_col = (255, 255, 255)
        border_col = (212, 216, 224)
        text_col = (24, 26, 31)
        sub_col = (94, 102, 118)
        slot_bg = (234, 236, 240)
    else:
        bg_col = (18, 20, 24)
        card_col = (28, 32, 39)
        border_col = (54, 61, 74)
        text_col = (244, 246, 250)
        sub_col = (166, 174, 190)
        slot_bg = (14, 16, 20)

    loaded: List[Tuple[Image.Image, str]] = []
    for idx, src in enumerate(inputs):
        with Image.open(src) as raw:
            im = to_rgb_over_bg(raw, slot_bg)
        lbl = labels[idx] if idx < len(labels) else humanize_stem(src.stem)
        loaded.append((im, lbl))

    if ratio is None:
        ref_w, ref_h = loaded[0][0].size
        tile_height = max(120, int(round(tile_width * (ref_h / max(1, ref_w)))))
    else:
        tile_height = max(120, int(round(tile_width * (ratio[1] / ratio[0]))))

    n = len(loaded)
    n_cols = min(n, choose_grid_cols(n, cols))
    n_rows = int(math.ceil(n / n_cols))

    outer_pad = 44
    gap = 28
    card_pad = 14
    label_h = 58
    title_h = 0
    if title and subtitle:
        title_h = 114
    elif title:
        title_h = 84

    card_w = tile_width + card_pad * 2
    card_h = tile_height + card_pad * 2 + label_h

    sheet_w = outer_pad * 2 + n_cols * card_w + (n_cols - 1) * gap
    sheet_h = outer_pad * 2 + title_h + n_rows * card_h + (n_rows - 1) * gap

    canvas = Image.new("RGB", (sheet_w, sheet_h), bg_col)
    draw = ImageDraw.Draw(canvas)

    title_font = resolve_font(DEFAULT_BOLD_FONTS, max(28, min(46, sheet_w // 48)))
    sub_font = resolve_font(DEFAULT_REGULAR_FONTS, max(18, min(26, sheet_w // 82)))
    label_font = resolve_font(DEFAULT_BOLD_FONTS, max(20, min(30, tile_width // 28)))
    meta_font = resolve_font(DEFAULT_REGULAR_FONTS, max(16, min(22, tile_width // 40)))

    if title:
        tb = draw.textbbox((0, 0), title, font=title_font)
        tw = tb[2] - tb[0]
        tx = (sheet_w - tw) / 2.0 - tb[0]
        ty = outer_pad + 6 - tb[1]
        draw.text((tx, ty), title, font=title_font, fill=text_col)
        if subtitle:
            sb = draw.textbbox((0, 0), subtitle, font=sub_font)
            sw = sb[2] - sb[0]
            sx = (sheet_w - sw) / 2.0 - sb[0]
            sy = outer_pad + 58 - sb[1]
            draw.text((sx, sy), subtitle, font=sub_font, fill=sub_col)
        line_y = outer_pad + title_h - 14
        draw.line([(outer_pad, line_y), (sheet_w - outer_pad, line_y)], fill=border_col, width=2)

    grid_top = outer_pad + title_h
    for idx, (im, label) in enumerate(loaded):
        r = idx // n_cols
        c = idx % n_cols
        items_in_row = min(n_cols, n - r * n_cols)
        row_total_w = items_in_row * card_w + (items_in_row - 1) * gap
        row_left = (sheet_w - row_total_w) // 2

        cx = row_left + c * (card_w + gap)
        cy = grid_top + r * (card_h + gap)

        draw.rounded_rectangle(
            (cx, cy, cx + card_w - 1, cy + card_h - 1),
            radius=18,
            fill=card_col,
            outline=border_col,
            width=2,
        )

        sx = cx + card_pad
        sy = cy + card_pad
        draw.rounded_rectangle(
            (sx, sy, sx + tile_width - 1, sy + tile_height - 1),
            radius=10,
            fill=slot_bg,
        )

        scale = min(tile_width / im.width, tile_height / im.height)
        fit_w = max(1, int(round(im.width * scale)))
        fit_h = max(1, int(round(im.height * scale)))
        resized = im.resize((fit_w, fit_h), Image.LANCZOS)
        ox = sx + (tile_width - fit_w) // 2
        oy = sy + (tile_height - fit_h) // 2
        canvas.paste(resized, (ox, oy))

        label_cy = sy + tile_height + label_h / 2.0 + 3
        lb = draw.textbbox((0, 0), label, font=label_font)
        lw = lb[2] - lb[0]
        lh = lb[3] - lb[1]
        lx = cx + (card_w - lw) / 2.0 - lb[0]
        ly = label_cy - lh / 2.0 - lb[1]
        draw.text((lx, ly), label, font=label_font, fill=text_col)

        if show_badges:
            badge_txt = f"#{idx + 1}"
            bb = draw.textbbox((0, 0), badge_txt, font=meta_font)
            draw.text(
                (cx + card_w - card_pad - (bb[2] - bb[0]) - 6, label_cy - (bb[3] - bb[1]) / 2.0 - bb[1]),
                badge_txt,
                font=meta_font,
                fill=sub_col,
            )

    fmt_used = save_sheet_image(canvas, out_path, quality=quality)
    size_kb = out_path.stat().st_size / 1024.0
    print(
        f"[SHOWCASE] Saved {out_path} ({sheet_w}x{sheet_h}, {n} tile(s), {n_cols}x{n_rows}, "
        f"{fmt_used}, {size_kb:.1f} KB)"
    )
    return out_path


def collect_inputs(explicit: List[str], input_dir: Optional[str], glob_pattern: str) -> List[Path]:
    paths: List[Path] = []
    for raw in explicit:
        p = Path(raw).resolve()
        if not p.is_file():
            raise FileNotFoundError(f"Input image not found: {p}")
        paths.append(p)
    if input_dir:
        d = Path(input_dir).resolve()
        if not d.is_dir():
            raise FileNotFoundError(f"Input directory not found: {d}")
        found = [p for p in d.glob(glob_pattern) if p.is_file() and p.suffix.lower() in IMAGE_EXTS]
        found.sort(key=natural_sort_key)
        for p in found:
            if p not in paths:
                paths.append(p)
    return paths


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Build lightweight labeled showcase/comparison sheets for any POD carrier (defaults to JPEG q=91 for .jpg)."
    )
    parser.add_argument("--inputs", nargs="*", default=[], help="Ordered input image files.")
    parser.add_argument("--input-dir", help="Optional directory to scan for images.")
    parser.add_argument("--glob", default="*", help="Filename glob inside --input-dir (default: '*').")
    parser.add_argument("--out", required=True, help="Output file path (.jpg recommended for Git; .png/.webp also supported).")
    parser.add_argument("--labels", nargs="*", default=[], help="Optional per-tile labels matching input order.")
    parser.add_argument("--title", help="Optional main header title.")
    parser.add_argument("--subtitle", help="Optional secondary header subtitle.")
    parser.add_argument("--ratio", type=parse_ratio, default=None, help="Tile aspect ratio W:H or 'auto' (default: auto from first image).")
    parser.add_argument("--cols", type=int, help="Explicit grid columns (auto-balanced if omitted).")
    parser.add_argument("--tile-width", type=int, default=860, help="Tile width in px (default: 860).")
    parser.add_argument("--theme", choices=("dark", "light"), default="dark", help="Sheet theme (default: dark).")
    parser.add_argument("--no-badges", action="store_true", help="Hide #1..#N corner badges on tiles.")
    parser.add_argument("--quality", type=int, default=91, help="JPEG/WEBP quality 60..98 (default: 91).")
    return parser


def main() -> int:
    configure_utf8_stdio()
    args = build_parser().parse_args()
    inputs = collect_inputs(args.inputs, args.input_dir, args.glob)
    if not inputs:
        print("No input images found. Provide --inputs and/or --input-dir.", file=sys.stderr)
        return 2
    if args.labels and len(args.labels) != len(inputs):
        print(f"--labels count ({len(args.labels)}) must match input count ({len(inputs)}).", file=sys.stderr)
        return 2

    quality = max(60, min(98, args.quality))
    build_showcase_sheet(
        inputs=inputs,
        labels=args.labels,
        out_path=Path(args.out).resolve(),
        ratio=args.ratio,
        title=args.title,
        subtitle=args.subtitle,
        cols=args.cols,
        tile_width=args.tile_width,
        theme=args.theme,
        show_badges=not args.no_badges,
        quality=quality,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
