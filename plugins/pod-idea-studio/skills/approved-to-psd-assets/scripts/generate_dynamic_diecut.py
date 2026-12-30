#!/usr/bin/env python3
"""Generate a smooth die-cut silhouette & top eyelet FILE CUT from any RGBA artwork.

Features:
  - 100% PIL disk I/O (safe for Vietnamese Unicode paths on Windows; zero cv2.imread/imwrite).
  - Supersampled morphological offset + Gaussian-threshold contour smoothing for crisp vector-like
    die-cut edges (zero jagged pixel steps).
  - Automatic top-crest eyelet tab placement with zero overlap between the hanging hole and art.
  - Physical vendor tolerance audit: hole diameter >= 0.09 in, surrounding wall >= 0.12 in
    (recommended target: 0.13-0.15 in).
  - Optional 2-zone stacked output (top FILE CUT + bottom artwork aligned at +zone_h).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, Optional, Tuple

import cv2
import numpy as np
from PIL import Image

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def parse_size(spec: str) -> Tuple[int, int]:
    parts = spec.lower().split("x")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError(f"Expected WxH size, got: {spec!r}")
    w, h = int(parts[0].strip()), int(parts[1].strip())
    if w <= 0 or h <= 0:
        raise argparse.ArgumentTypeError(f"Size must be positive: {spec!r}")
    return w, h


def _smooth_binary_mask(mask_bool: np.ndarray, blur_sigma: float) -> np.ndarray:
    if blur_sigma <= 0.2:
        return mask_bool
    f = mask_bool.astype(np.float32) * 255.0
    k = max(3, int(round(blur_sigma * 6)) | 1)
    blurred = cv2.GaussianBlur(f, (k, k), blur_sigma)
    return blurred >= 127.5


def build_dynamic_diecut(
    rgba_im: Image.Image,
    dpi: float = 300.0,
    offset_mm: float = 3.0,
    hole_in: float = 0.125,
    wall_in: float = 0.14,
    supersample: int = 2,
    alpha_thresh: int = 32,
    pad_extra_px: int = 24,
) -> Tuple[Image.Image, Image.Image, Image.Image, Dict[str, object]]:
    """Return (cut_rgba, mask_l, aligned_art_rgba, audit_dict) at target DPI."""
    ss = max(1, min(4, int(supersample)))
    px_per_in = float(dpi)
    offset_px = max(2, int(round((offset_mm / 25.4) * px_per_in)))
    hole_r_px = max(4.0, (hole_in * px_per_in) / 2.0)
    wall_px = max(4.0, wall_in * px_per_in)
    outer_r_px = hole_r_px + wall_px

    src = rgba_im.convert("RGBA")
    sw, sh = src.size
    arr_a = np.asarray(src.split()[-1], dtype=np.uint8)
    fg = arr_a >= alpha_thresh
    if int(fg.sum()) < 20:
        raise ValueError("Input RGBA image contains almost no opaque foreground pixels.")

    ys, xs = np.where(fg)
    # Find upper crest centroid within top 12 px of the foreground top edge
    top_y = int(ys.min())
    crest_xs = xs[ys <= top_y + 12]
    crest_x = int(round(float(np.median(crest_xs)))) if crest_xs.size else int(round(float(xs.mean())))

    # Guarantee generous canvas headroom for border offset + eyelet tab
    pad_side = offset_px + pad_extra_px
    tab_extra_top = int(np.ceil(outer_r_px * 2.0)) + pad_extra_px
    pad_top = max(pad_side, tab_extra_top)
    pad_bot = pad_side

    # Place hole center above the foreground top edge so hole + inner rim never touches art
    out_w = sw + 2 * pad_side
    out_h = sh + pad_top + pad_bot
    art_ox = pad_side
    art_oy = pad_top

    art_canvas = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    art_canvas.paste(src, (art_ox, art_oy), src)

    # Work at supersampled resolution for razor-smooth contour & hole anti-aliasing
    ws, hs = out_w * ss, out_h * ss
    fg_full = np.asarray(art_canvas.split()[-1], dtype=np.uint8)
    fg_ss = np.asarray(
        Image.fromarray(fg_full, mode="L").resize((ws, hs), Image.BILINEAR),
        dtype=np.uint8,
    ) >= alpha_thresh

    off_ss = max(2, offset_px * ss)
    ksize = off_ss * 2 + 1
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (ksize, ksize))
    dilated = cv2.dilate(fg_ss.astype(np.uint8), kernel, iterations=1) > 0
    # Smooth stair-step contours without shrinking the outer border margin
    smooth_body = _smooth_binary_mask(dilated, blur_sigma=max(1.5, off_ss * 0.22))

    # Attach circular eyelet tab seamlessly above the crest
    hole_cx = art_ox + crest_x
    art_top_abs = art_oy + top_y
    hole_cy = int(round(art_top_abs - max(offset_px, 4) - hole_r_px - max(3.0, wall_px * 0.35)))
    # Ensure hole center stays well inside top canvas margin
    min_hole_cy = int(np.ceil(outer_r_px)) + 8
    if hole_cy < min_hole_cy:
        shift_down = min_hole_cy - hole_cy
        hole_cy += shift_down
        art_oy += shift_down
        out_h += shift_down
        new_art = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
        new_art.paste(src, (art_ox, art_oy), src)
        art_canvas = new_art
        ws, hs = out_w * ss, out_h * ss
        pad_arr = np.zeros((shift_down * ss, ws), dtype=bool)
        smooth_body = np.vstack([pad_arr, smooth_body])

    yy, xx = np.ogrid[:hs, :ws]
    hcx_s = hole_cx * ss
    hcy_s = hole_cy * ss
    dist2 = (xx - hcx_s) ** 2 + (yy - hcy_s) ** 2
    outer_tab = dist2 <= (outer_r_px * ss) ** 2
    # Add short vertical bridge collar so the tab joins the body without a pinch waist
    bridge_half_w = int(round(outer_r_px * ss * 0.88))
    bridge_bot = min(hs, (art_oy + top_y + max(offset_px, 6)) * ss)
    bridge = (
        (np.abs(xx - hcx_s) <= bridge_half_w)
        & (yy >= hcy_s)
        & (yy <= bridge_bot)
    )
    combined_ss = smooth_body | outer_tab | bridge
    combined_ss = _smooth_binary_mask(combined_ss, blur_sigma=max(1.2, 2.0 * ss))

    # Punch crisp circular hanging hole
    hole_ss = dist2 <= (hole_r_px * ss) ** 2
    cut_ss = combined_ss & (~hole_ss)

    # Anti-aliased downsample via PIL
    cut_alpha_im = Image.fromarray((cut_ss.astype(np.uint8) * 255), mode="L").resize((out_w, out_h), Image.LANCZOS)
    cut_rgba = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    black_fill = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 255))
    cut_rgba.paste(black_fill, (0, 0), cut_alpha_im)

    # Interior printable mask (body contour without hole)
    mask_l = cut_alpha_im.copy()

    # Exact physical verification against generated binary cut
    cut_bin = np.asarray(cut_alpha_im, dtype=np.uint8) >= 128
    # Confirm hole pixels do not overlap opaque art pixels
    art_bin = np.asarray(art_canvas.split()[-1], dtype=np.uint8) >= alpha_thresh
    hole_bin_1x = np.asarray(
        Image.fromarray((hole_ss.astype(np.uint8) * 255), mode="L").resize((out_w, out_h), Image.NEAREST),
        dtype=np.uint8,
    ) >= 128
    hole_art_overlap = int((hole_bin_1x & art_bin).sum())

    # Measure minimum wall thickness around hole along cardinal directions
    top_wall_px = 0
    hy0 = max(0, int(round(hole_cy - hole_r_px)))
    hx0 = max(0, int(round(hole_cx - hole_r_px)))
    hx1 = min(out_w - 1, int(round(hole_cx + hole_r_px)))
    for y in range(hy0 - 1, -1, -1):
        if cut_bin[y, hole_cx]:
            top_wall_px += 1
        else:
            break
    left_wall_px = 0
    for x in range(hx0 - 1, -1, -1):
        if cut_bin[hole_cy, x]:
            left_wall_px += 1
        else:
            break
    right_wall_px = 0
    for x in range(hx1 + 1, out_w):
        if cut_bin[hole_cy, x]:
            right_wall_px += 1
        else:
            break
    min_wall_px = min(top_wall_px, left_wall_px, right_wall_px)
    actual_hole_in = (hole_r_px * 2.0) / px_per_in
    actual_wall_in = min_wall_px / px_per_in
    status = "PASS" if (actual_hole_in >= 0.09 and actual_wall_in >= 0.12 and hole_art_overlap == 0) else "WARN"

    audit: Dict[str, object] = {
        "status": status,
        "canvas_size": [out_w, out_h],
        "dpi": dpi,
        "offset_mm": offset_mm,
        "offset_px": offset_px,
        "hole_center": [hole_cx, hole_cy],
        "hole_diameter_px": round(hole_r_px * 2.0, 2),
        "hole_diameter_in": round(actual_hole_in, 4),
        "min_wall_px": min_wall_px,
        "min_wall_in": round(actual_wall_in, 4),
        "hole_art_overlap_px": hole_art_overlap,
        "target_note": "hole >= 0.09 in, wall >= 0.12 in (ideal 0.13-0.15 in), hole_art_overlap == 0",
    }
    return cut_rgba, mask_l, art_canvas, audit


def compose_two_zone(
    cut_rgba: Image.Image,
    art_rgba: Image.Image,
    canvas_size: Tuple[int, int],
    margin_px: int = 40,
) -> Image.Image:
    """Fit top FILE CUT + bottom artwork centered inside a stacked W x H 2-zone sheet."""
    cw, ch = canvas_size
    zone_h = ch // 2
    avail_w = max(32, cw - 2 * margin_px)
    avail_h = max(32, zone_h - 2 * margin_px)
    sw, sh = cut_rgba.size
    sc = min(avail_w / float(sw), avail_h / float(sh))
    nw = max(1, int(round(sw * sc)))
    nh = max(1, int(round(sh * sc)))
    ox = (cw - nw) // 2
    oy_top = (zone_h - nh) // 2
    oy_bot = zone_h + oy_top

    sheet = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    sheet.alpha_composite(cut_rgba.resize((nw, nh), Image.LANCZOS), (ox, oy_top))
    sheet.alpha_composite(art_rgba.resize((nw, nh), Image.LANCZOS), (ox, oy_bot))
    return sheet


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build a smooth offset die-cut FILE CUT mask with automatic top eyelet tab from any RGBA artwork."
    )
    parser.add_argument("--input", required=True, type=Path, help="Input transparent RGBA artwork PNG")
    parser.add_argument("--cut-out", required=True, type=Path, help="Output #000000 RGBA FILE CUT PNG")
    parser.add_argument("--mask-out", type=Path, default=None, help="Optional interior die-cut mask (L mode PNG)")
    parser.add_argument("--art-aligned-out", type=Path, default=None, help="Optional aligned artwork RGBA PNG")
    parser.add_argument("--two-zone-out", type=Path, default=None, help="Optional stacked FILE CUT + art PNG")
    parser.add_argument("--two-zone-canvas", type=parse_size, default=(1200, 2400), help="Stacked sheet WxH (default: 1200x2400)")
    parser.add_argument("--audit-json", type=Path, default=None, help="Optional path to save eyelet/offset audit JSON")
    parser.add_argument("--dpi", type=float, default=300.0, help="Target DPI (default: 300)")
    parser.add_argument("--offset-mm", type=float, default=3.0, help="Die-cut border margin in mm (default: 3.0)")
    parser.add_argument("--hole-in", type=float, default=0.125, help="Hanging hole diameter in inches (default: 0.125)")
    parser.add_argument("--wall-in", type=float, default=0.14, help="Surrounding eyelet wall thickness in inches (default: 0.14)")
    parser.add_argument("--supersample", type=int, default=2, help="Contour supersampling factor 1..4 (default: 2)")
    args = parser.parse_args()

    if not args.input.is_file():
        raise SystemExit(f"ERROR: Input RGBA file not found: {args.input}")

    rgba = Image.open(args.input).convert("RGBA")
    cut_rgba, mask_l, art_aligned, audit = build_dynamic_diecut(
        rgba_im=rgba,
        dpi=args.dpi,
        offset_mm=args.offset_mm,
        hole_in=args.hole_in,
        wall_in=args.wall_in,
        supersample=args.supersample,
    )

    dpi_tuple = (args.dpi, args.dpi)
    args.cut_out.parent.mkdir(parents=True, exist_ok=True)
    cut_rgba.save(args.cut_out, "PNG", dpi=dpi_tuple, optimize=True)
    print(f"[DIECUT] Saved FILE CUT ({cut_rgba.size[0]}x{cut_rgba.size[1]}): {args.cut_out}")

    if args.mask_out:
        args.mask_out.parent.mkdir(parents=True, exist_ok=True)
        mask_l.save(args.mask_out, "PNG", dpi=dpi_tuple, optimize=True)
        print(f"[DIECUT] Saved interior mask: {args.mask_out}")

    if args.art_aligned_out:
        args.art_aligned_out.parent.mkdir(parents=True, exist_ok=True)
        art_aligned.save(args.art_aligned_out, "PNG", dpi=dpi_tuple, optimize=True)
        print(f"[DIECUT] Saved aligned art: {args.art_aligned_out}")

    if args.two_zone_out:
        sheet = compose_two_zone(cut_rgba, art_aligned, args.two_zone_canvas)
        args.two_zone_out.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(args.two_zone_out, "PNG", dpi=dpi_tuple, optimize=True)
        print(f"[DIECUT] Saved 2-zone sheet ({args.two_zone_canvas[0]}x{args.two_zone_canvas[1]}): {args.two_zone_out}")

    print(
        f"[AUDIT:{audit['status']}] hole={audit['hole_diameter_in']} in ({audit['hole_diameter_px']}px) | "
        f"min_wall={audit['min_wall_in']} in ({audit['min_wall_px']}px) | "
        f"overlap={audit['hole_art_overlap_px']}px"
    )
    if args.audit_json:
        args.audit_json.parent.mkdir(parents=True, exist_ok=True)
        args.audit_json.write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
