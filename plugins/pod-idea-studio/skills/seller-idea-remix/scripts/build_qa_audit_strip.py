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
    mobile_width: int = 140,
    zoom: float = 2.5,
    crop_size: int = 160,
    focus_boxes: Optional[List[Tuple[int, int, int, int]]] = None,
    title: Optional[str] = None,
    quality: int = 92,
    no_dark_thumb: bool = False,
    competitor_grid_path: Optional[Path] = None,
) -> Path:
    im = Image.open(input_path)
    is_transparent = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
    if is_transparent:
        rgba = im.convert("RGBA")
        bg_d = Image.new("RGBA", rgba.size, (34, 37, 44, 255))
        bg_d.alpha_composite(rgba)
        rgb = bg_d.convert("RGB")
        bg_w = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        bg_w.alpha_composite(rgba)
        rgb_on_white = bg_w.convert("RGB")
    else:
        rgb = im.convert("RGB")
        rgb_on_white = rgb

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
    thumb_white_im = rgb_on_white.resize((thumb_w, thumb_h), Image.LANCZOS)
    thumb_dark_im = rgb.resize((thumb_w, thumb_h), Image.LANCZOS)

    mob_w = max(80, mobile_width)
    mob_h = max(32, int(round(ih * (mob_w / float(iw)))))
    mob_white_im = rgb_on_white.resize((mob_w, mob_h), Image.LANCZOS)

    zoom_tile = max(220, int(round(eff_crop * min(zoom, 3.0))))
    zoom_tile = min(zoom_tile, 360)
    zoom_grid_w = zoom_tile * 2 + pad
    zoom_label_h = 24
    zoom_grid_h = (zoom_tile + zoom_label_h) * 2 + pad

    mid_col_w = max(thumb_w + 48, mob_w + 48, 280)
    shelf_card_pad = 16
    shelf_col_h = (
        22 + thumb_h + shelf_card_pad * 2 + 16
        + 22 + mob_h + shelf_card_pad * 2 + 16
        + (0 if no_dark_thumb else (22 + thumb_h + shelf_card_pad * 2 + 16))
        + 52
    )

    comp_band_h = 0
    comp_tiles: List[Image.Image] = []
    if competitor_grid_path and competitor_grid_path.is_file():
        cg_im = Image.open(competitor_grid_path).convert("RGB")
        cg_w, cg_h = cg_im.size
        tile_src_w = max(1, cg_w // 2)
        for ti in range(2):
            crop_t = cg_im.crop((ti * tile_src_w, 0, min(cg_w, (ti + 1) * tile_src_w), cg_h))
            th_t = max(40, int(round(crop_t.size[1] * (thumb_w / float(crop_t.size[0])))))
            th_t = min(th_t, 260)
            comp_tiles.append(crop_t.resize((thumb_w, th_t), Image.LANCZOS))
        max_tile_h = max([thumb_h] + [t.size[1] for t in comp_tiles])
        comp_band_h = 46 + max_tile_h + 44

    canvas_w = pad + full_w + pad + mid_col_w + pad + zoom_grid_w + pad
    body_h = max(full_h, shelf_col_h, zoom_grid_h)
    canvas_h = header_h + section_h + body_h + pad + comp_band_h + 16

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

    # Section 2: MARKETPLACE SEARCH SHELF (WHITE #FFFFFF + MOBILE 140px + OPTIONAL DARK)
    x_mid = x_full + full_w + pad
    dr.text((x_mid, header_h + 6), "[2] SHELF THUMBNAILS (1:1)", font=f_sec, fill=accent)
    cur_y = y_top

    dr.text((x_mid, cur_y), f"[2A] {thumb_w}px DESKTOP ON #FFFFFF", font=f_sm, fill=text_muted)
    cur_y += 20
    mat_h_a = thumb_h + shelf_card_pad * 2
    dr.rectangle([x_mid, cur_y, x_mid + mid_col_w, cur_y + mat_h_a], fill=(255, 255, 255), outline=(226, 229, 235), width=1)
    canvas.paste(thumb_white_im, (x_mid + (mid_col_w - thumb_w) // 2, cur_y + shelf_card_pad))
    cur_y += mat_h_a + 14

    dr.text((x_mid, cur_y), f"[2B] {mob_w}px MOBILE ON #FFFFFF", font=f_sm, fill=text_muted)
    cur_y += 20
    mat_h_b = mob_h + shelf_card_pad * 2
    dr.rectangle([x_mid, cur_y, x_mid + mid_col_w, cur_y + mat_h_b], fill=(255, 255, 255), outline=(226, 229, 235), width=1)
    canvas.paste(mob_white_im, (x_mid + (mid_col_w - mob_w) // 2, cur_y + shelf_card_pad))
    cur_y += mat_h_b + 14

    if not no_dark_thumb:
        dr.text((x_mid, cur_y), f"[2C] {thumb_w}px ON DARK (#1E2128)", font=f_sm, fill=text_muted)
        cur_y += 20
        mat_h_c = thumb_h + shelf_card_pad * 2
        dr.rectangle([x_mid, cur_y, x_mid + mid_col_w, cur_y + mat_h_c], fill=(30, 33, 40), outline=panel_border, width=1)
        canvas.paste(thumb_dark_im, (x_mid + (mid_col_w - thumb_w) // 2, cur_y + shelf_card_pad))
        cur_y += mat_h_c + 12

    dr.text(
        (x_mid + 4, cur_y),
        "Exact 1:1 scale (no upscaling).\nCheck white-edge separation on #FFFFFF\nand 2s focal order 1->2->3.",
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

    # Optional Section 4: Competitor Shelf Pop Comparison on #FFFFFF
    if comp_tiles:
        sy = y_top + body_h + pad
        dr.text((pad, sy), f"[4] COMPETITOR SHELF COMPARISON ON #FFFFFF ({thumb_w}px)", font=f_sec, fill=accent)
        shelf_y = sy + 28
        max_tile_h = max([thumb_h] + [t.size[1] for t in comp_tiles])
        shelf_w = canvas_w - 2 * pad
        dr.rectangle([pad, shelf_y, pad + shelf_w, shelf_y + max_tile_h + 40], fill=(255, 255, 255), outline=(226, 229, 235), width=1)
        items = [("CANDIDATE", thumb_white_im, (18, 122, 62)), ("COMPETITOR A", comp_tiles[0], (96, 102, 114)), ("COMPETITOR B", comp_tiles[1], (96, 102, 114))]
        gap_s = 36
        total_items_w = sum(im_t.size[0] for _, im_t, _ in items) + gap_s * (len(items) - 1)
        sx = pad + max(16, (shelf_w - total_items_w) // 2)
        for lbl_s, im_t, col_s in items:
            iy = shelf_y + 12 + (max_tile_h - im_t.size[1]) // 2
            canvas.paste(im_t, (sx, iy))
            dr.rectangle([sx - 1, iy - 1, sx + im_t.size[0], iy + im_t.size[1]], outline=col_s if lbl_s == "CANDIDATE" else (210, 214, 220), width=2 if lbl_s == "CANDIDATE" else 1)
            dr.text((sx, shelf_y + max_tile_h + 18), lbl_s, font=f_sm, fill=col_s)
            sx += im_t.size[0] + gap_s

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
    parser.add_argument("--thumb-width", type=int, default=200, help="Exact 1:1 desktop thumbnail width in px (default: 200)")
    parser.add_argument("--mobile-width", type=int, default=140, help="Exact 1:1 mobile grid thumbnail width in px (default: 140)")
    parser.add_argument("--no-dark-thumb", action="store_true", help="Omit the optional dark-background 200px thumbnail tile")
    parser.add_argument("--competitor-grid", type=Path, default=None, help="Optional competitor shelf screenshot to compare at 200px on #FFFFFF")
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
        mobile_width=args.mobile_width,
        zoom=args.zoom,
        crop_size=args.crop_size,
        focus_boxes=boxes,
        title=args.title,
        quality=args.quality,
        no_dark_thumb=args.no_dark_thumb,
        competitor_grid_path=args.competitor_grid,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
