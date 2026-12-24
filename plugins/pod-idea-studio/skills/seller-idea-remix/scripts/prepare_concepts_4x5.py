"""Convert concept images (e.g. 3:4 JPGs from Nano Banana) into 4:5 PNGs and comparison sheets.

Replaces repetitive GĐ 1 boilerplate:
  - Pads non-matching aspect ratios using `reflect` (never single-column `np.repeat`)
    so textured linen/slate/studio backgrounds extend seamlessly without striping.
  - Saves crisp lossless RGB PNGs into `02_concepts/`.
  - Optionally composes a labeled comparison grid sheet (e.g. `layout_options_1_2_4_6.png`)
    with rounded cards, crisp TrueType labels, and dark or light studio framing.
"""

import argparse
import math
import os
import re
import sys
from pathlib import Path
from typing import List, Optional, Tuple

import numpy as np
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
    """Reconfigure stdout/stderr to UTF-8 so Vietnamese labels/paths print safely."""
    for stream in (sys.stdout, sys.stderr):
        reconf = getattr(stream, "reconfigure", None)
        if callable(reconf):
            try:
                reconf(encoding="utf-8", errors="replace")
            except Exception:
                pass


def natural_sort_key(path: Path) -> List[object]:
    """Sort paths naturally so concept_2 precedes concept_10."""
    return [int(tok) if tok.isdigit() else tok.lower() for tok in re.split(r"(\d+)", path.name)]


def parse_ratio(spec: str) -> Tuple[int, int]:
    """Parse 'W:H' ratio string into (rw, rh)."""
    parts = spec.split(":")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError(f"Invalid ratio '{spec}', expected 'W:H' (e.g. 4:5)")
    rw, rh = int(parts[0].strip()), int(parts[1].strip())
    if rw <= 0 or rh <= 0:
        raise argparse.ArgumentTypeError(f"Ratio values must be positive: '{spec}'")
    return rw, rh


def parse_size(spec: str) -> Tuple[int, int]:
    """Parse 'WxH' size string into (w, h)."""
    parts = spec.lower().split("x")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError(f"Invalid size '{spec}', expected 'WxH'")
    w, h = int(parts[0].strip()), int(parts[1].strip())
    if w <= 0 or h <= 0:
        raise argparse.ArgumentTypeError(f"Size values must be positive: '{spec}'")
    return w, h


def parse_hex_color(value: str) -> Tuple[int, int, int]:
    """Parse '#RRGGBB' into an RGB tuple."""
    cleaned = value.strip().lstrip("#")
    if len(cleaned) != 6:
        raise argparse.ArgumentTypeError(f"Invalid hex color '{value}', expected '#RRGGBB'")
    return int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16)


def resolve_font(candidates: List[str], size: int) -> ImageFont.ImageFont:
    """Return the first available TrueType font, falling back to Pillow default."""
    for fp in candidates:
        if os.path.isfile(fp):
            try:
                return ImageFont.truetype(fp, size)
            except OSError:
                continue
    return ImageFont.load_default()


def to_rgb_clean(im: Image.Image, bg_rgb: Tuple[int, int, int] = (255, 255, 255)) -> Image.Image:
    """Convert any image to a detached RGB copy, compositing transparency onto bg_rgb."""
    if im.mode == "RGB":
        return im.copy()
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        rgba = im.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (*bg_rgb, 255))
        return Image.alpha_composite(bg, rgba).convert("RGB")
    return im.convert("RGB")


def pad_array_safe_reflect(arr: np.ndarray, pad_y: Tuple[int, int], pad_x: Tuple[int, int]) -> np.ndarray:
    """Reflect-pad an HxWxC array safely even when pad >= image dimension."""
    out = arr
    py_top, py_bot = pad_y
    px_left, px_right = pad_x

    while py_top > 0 or py_bot > 0:
        max_step = max(1, out.shape[0] - 1)
        st = min(py_top, max_step)
        sb = min(py_bot, max_step)
        mode = "reflect" if out.shape[0] > 1 else "edge"
        out = np.pad(out, ((st, sb), (0, 0), (0, 0)), mode=mode)
        py_top -= st
        py_bot -= sb

    while px_left > 0 or px_right > 0:
        max_step = max(1, out.shape[1] - 1)
        sl = min(px_left, max_step)
        sr = min(px_right, max_step)
        mode = "reflect" if out.shape[1] > 1 else "edge"
        out = np.pad(out, ((0, 0), (sl, sr), (0, 0)), mode=mode)
        px_left -= sl
        px_right -= sr

    return out


def pad_to_ratio(
    im: Image.Image,
    ratio: Tuple[int, int],
    pad_mode: str = "reflect",
    pad_color: Tuple[int, int, int] = (255, 255, 255),
    target_size: Optional[Tuple[int, int]] = None,
) -> Image.Image:
    """Pad an RGB image to exact aspect ratio (without cropping or stretching)."""
    rgb = to_rgb_clean(im, pad_color)
    w, h = rgb.size
    rw, rh = ratio
    target_aspect = rw / rh
    cur_aspect = w / h

    pad_left = pad_right = pad_top = pad_bottom = 0
    if abs(cur_aspect - target_aspect) > 1e-4:
        if cur_aspect < target_aspect:
            # Too narrow -> pad left & right
            new_w = int(round(h * target_aspect))
            total_pad = max(0, new_w - w)
            pad_left = total_pad // 2
            pad_right = total_pad - pad_left
        else:
            # Too wide -> pad top & bottom
            new_h = int(round(w / target_aspect))
            total_pad = max(0, new_h - h)
            pad_top = total_pad // 2
            pad_bottom = total_pad - pad_top

    if pad_left or pad_right or pad_top or pad_bottom:
        arr = np.array(rgb)
        if pad_mode == "reflect":
            padded = pad_array_safe_reflect(arr, (pad_top, pad_bottom), (pad_left, pad_right))
        elif pad_mode == "edge":
            padded = np.pad(arr, ((pad_top, pad_bottom), (pad_left, pad_right), (0, 0)), mode="edge")
        elif pad_mode == "solid":
            padded = np.empty((h + pad_top + pad_bottom, w + pad_left + pad_right, 3), dtype=arr.dtype)
            padded[:, :] = np.array(pad_color, dtype=arr.dtype)
            padded[pad_top : pad_top + h, pad_left : pad_left + w] = arr
        else:
            raise ValueError(f"Unsupported pad mode: {pad_mode}")
        rgb = Image.fromarray(padded, mode="RGB")

    if target_size is not None and rgb.size != target_size:
        rgb = rgb.resize(target_size, Image.LANCZOS)
    return rgb


def humanize_stem(stem: str) -> str:
    """Turn 'concept_01_vintage' into 'Concept 01 Vintage'."""
    parts = [p for p in re.split(r"[_\-\s]+", stem) if p]
    return " ".join(p.capitalize() if not p.isupper() else p for p in parts) or stem


def choose_grid_cols(count: int, explicit_cols: Optional[int]) -> int:
    """Choose balanced grid columns for comparison sheets."""
    if explicit_cols is not None and explicit_cols > 0:
        return explicit_cols
    if count <= 1:
        return 1
    if count <= 4:
        return 2
    if count <= 6:
        return 3
    return int(math.ceil(math.sqrt(count)))


def build_comparison_sheet(
    items: List[Tuple[Image.Image, str]],
    out_path: Path,
    ratio: Tuple[int, int],
    title: Optional[str] = None,
    cols: Optional[int] = None,
    tile_width: int = 900,
    theme: str = "dark",
) -> None:
    """Compose a clean, labeled multi-tile comparison PNG for Seller approval."""
    if not items:
        raise ValueError("Cannot build comparison sheet with zero images.")

    n = len(items)
    n_cols = min(n, choose_grid_cols(n, cols))
    n_rows = int(math.ceil(n / n_cols))
    tile_height = int(round(tile_width * (ratio[1] / ratio[0])))

    outer_pad = 48
    gap = 32
    card_pad = 16
    label_h = 66
    title_h = 96 if title else 0

    if theme == "light":
        bg_col = (244, 245, 247)
        card_col = (255, 255, 255)
        border_col = (212, 216, 224)
        text_col = (24, 26, 31)
        sub_col = (84, 92, 106)
        slot_bg = (234, 236, 240)
    else:
        bg_col = (20, 22, 26)
        card_col = (30, 34, 41)
        border_col = (56, 63, 76)
        text_col = (244, 246, 250)
        sub_col = (168, 176, 192)
        slot_bg = (14, 16, 20)

    card_w = tile_width + card_pad * 2
    card_h = tile_height + card_pad * 2 + label_h

    sheet_w = outer_pad * 2 + n_cols * card_w + (n_cols - 1) * gap
    sheet_h = outer_pad * 2 + title_h + n_rows * card_h + (n_rows - 1) * gap

    canvas = Image.new("RGB", (sheet_w, sheet_h), bg_col)
    draw = ImageDraw.Draw(canvas)

    title_font = resolve_font(DEFAULT_BOLD_FONTS, 44)
    label_font = resolve_font(DEFAULT_BOLD_FONTS, 30)
    meta_font = resolve_font(DEFAULT_REGULAR_FONTS, 20)

    if title:
        tb = draw.textbbox((0, 0), title, font=title_font)
        tw = tb[2] - tb[0]
        th = tb[3] - tb[1]
        tx = (sheet_w - tw) / 2.0 - tb[0]
        ty = outer_pad + (title_h - 18 - th) / 2.0 - tb[1]
        draw.text((tx, ty), title, font=title_font, fill=text_col)
        # Subtle divider rule
        line_y = outer_pad + title_h - 14
        draw.line([(outer_pad, line_y), (sheet_w - outer_pad, line_y)], fill=border_col, width=2)

    grid_top = outer_pad + title_h
    for idx, (im, label) in enumerate(items):
        r = idx // n_cols
        c = idx % n_cols
        # Center the last row if it is incomplete
        items_in_row = min(n_cols, n - r * n_cols)
        row_total_w = items_in_row * card_w + (items_in_row - 1) * gap
        row_left = (sheet_w - row_total_w) // 2

        cx = row_left + c * (card_w + gap)
        cy = grid_top + r * (card_h + gap)

        # Card background & border
        draw.rounded_rectangle(
            (cx, cy, cx + card_w - 1, cy + card_h - 1),
            radius=20,
            fill=card_col,
            outline=border_col,
            width=2,
        )

        # Fit concept image cleanly inside tile slot
        sx = cx + card_pad
        sy = cy + card_pad
        draw.rounded_rectangle(
            (sx, sy, sx + tile_width - 1, sy + tile_height - 1),
            radius=12,
            fill=slot_bg,
        )
        scale = min(tile_width / im.width, tile_height / im.height)
        fit_w = max(1, int(round(im.width * scale)))
        fit_h = max(1, int(round(im.height * scale)))
        resized = im.resize((fit_w, fit_h), Image.LANCZOS)
        ox = sx + (tile_width - fit_w) // 2
        oy = sy + (tile_height - fit_h) // 2
        canvas.paste(resized, (ox, oy))

        # Centered label bar
        label_cy = sy + tile_height + label_h / 2.0 + 4
        lb = draw.textbbox((0, 0), label, font=label_font)
        lw = lb[2] - lb[0]
        lh = lb[3] - lb[1]
        lx = cx + (card_w - lw) / 2.0 - lb[0]
        ly = label_cy - lh / 2.0 - lb[1]
        draw.text((lx, ly), label, font=label_font, fill=text_col)

        # Subtle corner index badge (top-right inside label strip)
        badge_txt = f"#{idx + 1}"
        bb = draw.textbbox((0, 0), badge_txt, font=meta_font)
        draw.text((cx + card_w - card_pad - (bb[2] - bb[0]) - 6, ly + 6), badge_txt, font=meta_font, fill=sub_col)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    ext = out_path.suffix.lower()
    if ext in (".jpg", ".jpeg"):
        canvas.save(out_path, "JPEG", quality=91, optimize=True, progressive=True, subsampling=0)
        fmt_tag = "JPEG(q=91)"
    elif ext == ".webp":
        canvas.save(out_path, "WEBP", quality=91, method=6)
        fmt_tag = "WEBP(q=91)"
    else:
        canvas.save(out_path, "PNG", optimize=True)
        fmt_tag = "PNG"
    size_kb = out_path.stat().st_size / 1024.0
    print(f"[SHEET] Saved {out_path} ({sheet_w}x{sheet_h}, {n} tile(s), {n_cols}x{n_rows}, {fmt_tag}, {size_kb:.1f} KB)")


def collect_inputs(explicit: List[str], input_dir: Optional[str], glob_pattern: str) -> List[Path]:
    """Gather input image paths from --inputs and/or --input-dir."""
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
        description="Convert concept images to 4:5 PNGs (reflect padding) and build labeled comparison sheets."
    )
    parser.add_argument("--inputs", nargs="*", default=[], help="List of input image files.")
    parser.add_argument("--input-dir", help="Directory containing input images.")
    parser.add_argument("--glob", default="*", help="Filename glob inside --input-dir (default: '*').")
    parser.add_argument("--output-dir", help="Output directory for converted PNGs (required unless --sheet-only).")
    parser.add_argument("--names", nargs="*", default=[], help="Optional output filenames matching --inputs.")
    parser.add_argument("--keep-names", action="store_true", help="Keep source stems as <stem>.png.")
    parser.add_argument("--labels", nargs="*", default=[], help="Optional per-image labels for comparison sheet.")
    parser.add_argument("--ratio", type=parse_ratio, default=(4, 5), help="Target aspect ratio W:H (default: 4:5).")
    parser.add_argument("--target-size", type=parse_size, help="Optional final resize WxH after padding.")
    parser.add_argument(
        "--pad-mode",
        choices=("reflect", "edge", "solid"),
        default="reflect",
        help="Padding strategy (default: reflect).",
    )
    parser.add_argument("--pad-color", type=parse_hex_color, default=(255, 255, 255), help="RGB hex for --pad-mode solid.")
    parser.add_argument("--sheet-out", help="Optional output PNG path for labeled comparison grid sheet.")
    parser.add_argument("--sheet-title", help="Optional header title on comparison sheet.")
    parser.add_argument("--cols", type=int, help="Optional explicit grid columns for comparison sheet.")
    parser.add_argument("--tile-width", type=int, default=900, help="Tile width px on comparison sheet (default: 900).")
    parser.add_argument("--theme", choices=("dark", "light"), default="dark", help="Sheet theme (default: dark).")
    parser.add_argument("--sheet-only", action="store_true", help="Skip writing individual PNGs; only build --sheet-out.")
    return parser


def main() -> int:
    configure_utf8_stdio()
    args = build_parser().parse_args()

    inputs = collect_inputs(args.inputs, args.input_dir, args.glob)
    if not inputs:
        print("No input images found. Provide --inputs and/or --input-dir.", file=sys.stderr)
        return 2

    if not args.sheet_only and not args.output_dir:
        print("Provide --output-dir (or pass --sheet-only with --sheet-out).", file=sys.stderr)
        return 2

    if args.sheet_only and not args.sheet_out:
        print("--sheet-only requires --sheet-out.", file=sys.stderr)
        return 2

    if args.names and len(args.names) != len(inputs):
        print(f"--names count ({len(args.names)}) must match input count ({len(inputs)}).", file=sys.stderr)
        return 2

    if args.labels and len(args.labels) != len(inputs):
        print(f"--labels count ({len(args.labels)}) must match input count ({len(inputs)}).", file=sys.stderr)
        return 2

    out_dir = Path(args.output_dir).resolve() if args.output_dir else None
    if out_dir is not None and not args.sheet_only:
        out_dir.mkdir(parents=True, exist_ok=True)

    sheet_items: List[Tuple[Image.Image, str]] = []
    for idx, src in enumerate(inputs):
        with Image.open(src) as raw_im:
            orig_size = raw_im.size
            converted = pad_to_ratio(
                raw_im,
                ratio=args.ratio,
                pad_mode=args.pad_mode,
                pad_color=args.pad_color,
                target_size=args.target_size,
            )

        if args.names:
            out_name = args.names[idx]
            if not out_name.lower().endswith(".png"):
                out_name += ".png"
        elif args.keep_names:
            out_name = f"{src.stem}.png"
        else:
            out_name = f"concept_{idx + 1:02d}.png"

        if not args.sheet_only and out_dir is not None:
            dest = out_dir / out_name
            converted.save(dest, "PNG", optimize=True)
            print(
                f"[PNG] {src.name} ({orig_size[0]}x{orig_size[1]}) -> "
                f"{dest} ({converted.width}x{converted.height}, mode={args.pad_mode})"
            )

        label = args.labels[idx] if args.labels else humanize_stem(Path(out_name).stem)
        sheet_items.append((converted, label))

    if args.sheet_out:
        build_comparison_sheet(
            items=sheet_items,
            out_path=Path(args.sheet_out).resolve(),
            ratio=args.ratio,
            title=args.sheet_title,
            cols=args.cols,
            tile_width=args.tile_width,
            theme=args.theme,
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
