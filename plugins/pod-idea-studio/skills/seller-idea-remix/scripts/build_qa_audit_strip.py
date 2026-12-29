#!/usr/bin/env python3
"""Build a single-image visual QA audit strip for read_file inspection (GĐ 1 & GĐ 3).

Outputs one dark-neutral JPEG/PNG containing 3 labeled sections:
  1. [FULL PREVIEW] — Complete image scaled cleanly for overall composition review.
  2. [TRUE 200px THUMBNAIL] — Exact 200 px wide preview at 1:1 scale (NO upscaling)
     so legibility and focal hierarchy on marketplace search grids are judged honestly.
  3. [2.5x DETAIL CROPS] — 2x2 grid of zoomed detail crops at borders, corners,
     and text/contact regions.

Unicode-safe Windows I/O: uses PIL.Image for all disk reads and writes.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def load_font(size: int) -> ImageFont.ImageFont:
    for cand in (
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ):
        if Path(cand).is_file():
            try:
                return ImageFont.truetype(cand, size)
            except Exception:
                pass
    return ImageFont.load_default()


def parse_box(spec: str) -> Tuple[int, int, int, int]:
    parts = [p.strip() for p in spec.split(",")]
    if len(parts) != 4:
        raise ValueError(f"Expected X0,Y0,X1,Y1 focus box, got: {spec!r}")
    x0, y0, x1, y1 = (int(round(float(p))) for p in parts)
    if x1 <= x0 or y1 <= y0:
        raise ValueError(f"Invalid focus box (x1>x0 and y1>y0 required): {spec!r}")
    return (x0, y0, x1, y1)


def detect_content_bbox(rgb_im: Image.Image) -> Tuple[int, int, int, int]:
    """Detect approximate high-detail/non-uniform content bbox, falling back to full image."""
    w, h = rgb_im.size
    arr = np.asarray(rgb_im, dtype=np.float32)
    border = np.concatenate([arr[0, :, :], arr[-1, :, :], arr[:, 0, :], arr[:, -1, :]], axis=0)
    bg_med = np.median(border, axis=0)
    diff = np.linalg.norm(arr - bg_med[None, None, :], axis=2)
    # Use a stricter threshold first so textured mats/stone/paper don't swallow the entire frame
    for thresh in (38.0, 24.0):
        ys, xs = np.where(diff > thresh)
        if xs.size >= max(100, int(w * h * 0.03)) and (xs.max() - xs.min()) < int(w * 0.96):
            return (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
    return (0, 0, w, h)


def make_auto_focus_boxes(rgb_im: Image.Image, crop_size: int) -> List[Tuple[str, Tuple[int, int, int, int]]]:
    """Pick 4 informative crops: highest-detail window inside each of 4 quadrants of content bbox."""
    w, h = rgb_im.size
    x0, y0, x1, y1 = detect_content_bbox(rgb_im)
    gray = np.asarray(rgb_im.convert("L"), dtype=np.float32)
    gx = np.abs(np.diff(gray, axis=1, prepend=gray[:, :1]))
    gy = np.abs(np.diff(gray, axis=0, prepend=gray[:1, :]))
    edge = gx + gy

    # Downsample edge map for fast local detail scoring
    half = max(32, crop_size // 2)
    mid_x = (x0 + x1) // 2
    mid_y = (y0 + y1) // 2
    quads = [
        ("Top-Left Detail", (x0, y0, max(x0 + 1, mid_x), max(y0 + 1, mid_y))),
        ("Top-Right Detail", (min(x1 - 1, mid_x), y0, x1, max(y0 + 1, mid_y))),
        ("Bottom-Left Detail", (x0, min(y1 - 1, mid_y), max(x0 + 1, mid_x), y1)),
        ("Bottom-Right Detail", (min(x1 - 1, mid_x), min(y1 - 1, mid_y), x1, y1)),
    ]

    def _clamp_box(px: int, py: int) -> Tuple[int, int, int, int]:
        bx0 = max(0, min(w - crop_size, px - half))
        by0 = max(0, min(h - crop_size, py - half))
        return (bx0, by0, min(w, bx0 + crop_size), min(h, by0 + crop_size))

    step = max(12, crop_size // 5)
    out: List[Tuple[str, Tuple[int, int, int, int]]] = []
    for label, (qx0, qy0, qx1, qy1) in quads:
        best_score = -1.0
        best_pt = ((qx0 + qx1) // 2, (qy0 + qy1) // 2)
        ys = list(range(max(qy0, half), max(max(qy0, half) + 1, qy1 - half), step))
        xs = list(range(max(qx0, half), max(max(qx0, half) + 1, qx1 - half), step))
        for cy in ys:
            for cx in xs:
                bx0, by0, bx1, by1 = _clamp_box(cx, cy)
                score = float(edge[by0:by1, bx0:bx1].mean())
                if score > best_score:
                    best_score = score
                    best_pt = (cx, cy)
        out.append((label, _clamp_box(best_pt[0], best_pt[1])))
    return out


def build_qa_strip(
    input_path: Path,
    out_path: Path,
    thumb_width: int = 200,
    zoom: float = 2.5,
    crop_size: int = 160,
    focus_boxes: Optional[List[Tuple[int, int, int, int]]] = None,
    title: Optional[str] = None,
    quality: int = 92,
) -> Path:
    im = Image.open(input_path)
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        rgba = im.convert("RGBA")
        # Composite onto mid-dark matte so both white & dark strokes remain visible
        bg = Image.new("RGBA", rgba.size, (34, 37, 44, 255))
        bg.alpha_composite(rgba)
        rgb = bg.convert("RGB")
    else:
        rgb = im.convert("RGB")

    iw, ih = rgb.size
    eff_crop = max(32, min(crop_size, iw, ih))

    if focus_boxes:
        crops_spec: List[Tuple[str, Tuple[int, int, int, int]]] = [
            (f"Focus {idx + 1}", (max(0, b[0]), max(0, b[1]), min(iw, b[2]), min(ih, b[3])))
            for idx, b in enumerate(focus_boxes[:4])
        ]
    else:
        crops_spec = make_auto_focus_boxes(rgb, eff_crop)

    # Panel sizes
    pad = 24
    header_h = 58
    section_h = 30
    full_target_h = 720
    full_scale = min(full_target_h / float(ih), 760.0 / float(iw))
    full_w = max(120, int(round(iw * full_scale)))
    full_h = max(120, int(round(ih * full_scale)))
    full_im = rgb.resize((full_w, full_h), Image.LANCZOS)

    thumb_w = max(80, thumb_width)
    thumb_h = max(40, int(round(ih * (thumb_w / float(iw)))))
    thumb_im = rgb.resize((thumb_w, thumb_h), Image.LANCZOS)

    zoom_tile = max(220, int(round(eff_crop * min(zoom, 3.0))))
    zoom_tile = min(zoom_tile, 360)
    zoom_grid_w = zoom_tile * 2 + pad
    zoom_label_h = 24
    zoom_grid_h = (zoom_tile + zoom_label_h) * 2 + pad

    mid_col_w = max(thumb_w + 48, 280)
    canvas_w = pad + full_w + pad + mid_col_w + pad + zoom_grid_w + pad
    body_h = max(full_h, thumb_h + 120, zoom_grid_h)
    canvas_h = header_h + section_h + body_h + pad + 16

    bg_color = (27, 29, 34)
    panel_border = (86, 92, 106)
    text_main = (240, 242, 246)
    text_muted = (176, 184, 198)
    accent = (108, 196, 255)

    canvas = Image.new("RGB", (canvas_w, canvas_h), bg_color)
    dr = ImageDraw.Draw(canvas)
    f_title = load_font(22)
    f_sec = load_font(15)
    f_sm = load_font(13)

    hdr = title or f"QA AUDIT STRIP — {input_path.name} ({iw}x{ih}px)"
    dr.text((pad, 16), hdr, font=f_title, fill=text_main)
    dr.line([(pad, header_h - 4), (canvas_w - pad, header_h - 4)], fill=(58, 62, 72), width=1)

    y_top = header_h + section_h

    # Section 1: FULL PREVIEW
    x_full = pad
    dr.text((x_full, header_h + 6), "[1] FULL PREVIEW", font=f_sec, fill=accent)
    canvas.paste(full_im, (x_full, y_top))
    dr.rectangle([x_full - 1, y_top - 1, x_full + full_w, y_top + full_h], outline=panel_border, width=1)

    # Section 2: TRUE 200px THUMBNAIL (1:1 pixel scale)
    x_mid = x_full + full_w + pad
    dr.text((x_mid, header_h + 6), f"[2] TRUE {thumb_w}px THUMB (1:1)", font=f_sec, fill=accent)
    mat_w = mid_col_w
    mat_h = thumb_h + 48
    dr.rectangle([x_mid, y_top, x_mid + mat_w, y_top + mat_h], fill=(238, 239, 242), outline=panel_border, width=1)
    tx_off = x_mid + (mat_w - thumb_w) // 2
    ty_off = y_top + 24
    canvas.paste(thumb_im, (tx_off, ty_off))
    dr.text(
        (x_mid + 8, y_top + mat_h + 12),
        f"Displayed at exact {thumb_w}x{thumb_h}px\n(no upscaling — check 2s readability\nand hero focal order 1->2->3).",
        font=f_sm,
        fill=text_muted,
    )

    # Section 3: 2.5x DETAIL CROPS (2x2)
    x_zoom = x_mid + mid_col_w + pad
    dr.text((x_zoom, header_h + 6), f"[3] {zoom:.1f}x DETAIL CROPS (EDGES & TEXT)", font=f_sec, fill=accent)
    for idx, (lbl, box) in enumerate(crops_spec):
        r = idx // 2
        c = idx % 2
        bx = x_zoom + c * (zoom_tile + pad)
        by = y_top + r * (zoom_tile + zoom_label_h + pad)
        crop = rgb.crop(box)
        zoomed = crop.resize((zoom_tile, zoom_tile), Image.LANCZOS)
        dr.text((bx, by), f"{lbl} ({box[0]},{box[1]}-{box[2]},{box[3]})", font=f_sm, fill=text_muted)
        canvas.paste(zoomed, (bx, by + zoom_label_h))
        dr.rectangle(
            [bx - 1, by + zoom_label_h - 1, bx + zoom_tile, by + zoom_label_h + zoom_tile],
            outline=panel_border,
            width=1,
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.suffix.lower() in (".jpg", ".jpeg"):
        canvas.save(out_path, "JPEG", quality=quality, subsampling=0, optimize=True)
    else:
        canvas.save(out_path, "PNG", optimize=True)
    print(f"[QA] Saved audit strip ({canvas_w}x{canvas_h}): {out_path}")
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate a 1-image QA audit strip (FULL + true 200px thumb + 2.5x detail crops) for read_file inspection."
    )
    parser.add_argument("--input", type=Path, required=True, help="Input concept, preview, or mockup image")
    parser.add_argument("--out", type=Path, required=True, help="Output QA strip path (.jpg recommended or .png)")
    parser.add_argument("--thumb-width", type=int, default=200, help="Exact 1:1 thumbnail width in px (default: 200)")
    parser.add_argument("--zoom", type=float, default=2.5, help="Zoom label/factor for detail crops (default: 2.5)")
    parser.add_argument("--crop-size", type=int, default=160, help="Source square crop size in px for auto crops (default: 160)")
    parser.add_argument("--focus-box", type=str, action="append", help="Optional explicit focus box X0,Y0,X1,Y1 (repeatable up to 4)")
    parser.add_argument("--title", type=str, default=None, help="Optional header title")
    parser.add_argument("--quality", type=int, default=92, help="JPEG quality when --out ends in .jpg (default: 92)")
    args = parser.parse_args()

    if not args.input.is_file():
        raise SystemExit(f"ERROR: Input image not found: {args.input}")

    boxes = [parse_box(b) for b in args.focus_box] if args.focus_box else None
    build_qa_strip(
        input_path=args.input,
        out_path=args.out,
        thumb_width=args.thumb_width,
        zoom=args.zoom,
        crop_size=args.crop_size,
        focus_boxes=boxes,
        title=args.title,
        quality=args.quality,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
