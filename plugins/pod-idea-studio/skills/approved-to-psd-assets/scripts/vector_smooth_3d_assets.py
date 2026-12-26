#!/usr/bin/env python3
"""Vector-Smooth 4x B-Spline Contour Refiner & 300-DPI Procedural Hardwood Engine.

Distilled from the Heart & Infinity 3D Wooden Car Visor Clip v3 production rebuild.
Solves two critical GĐ 2 production defects when converting 1K AI concepts into
300-DPI CNC/laser/die-cut PSD assets:
  1. Jagged 1K AI raster edges, bokeh bites, and perspective double-edge haze:
     Re-traces binary/alpha masks via corner-preserving Cubic B-Splines
     (`scipy.interpolate.splprep`) rasterized at 4x supersampling (e.g. 7200x7200)
     and Lanczos-downsampled to native 300 DPI -> razor-sharp vector-smooth curves.
  2. Blurry upscaled AI wood textures:
     Synthesizes native 300-DPI (2x supersampled) photorealistic hardwood grain
     (cathedral growth rings + fine fibers + hardwood pores) masked cleanly to any
     silhouette or calligraphic inlay ribbon.

Unicode-safe Windows I/O: uses PIL (`Image.open` / `Image.save`) for all disk operations
(never `cv2.imread` / `cv2.imwrite`, which fail on Vietnamese paths).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image
from scipy.interpolate import splev, splprep

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# 6 Battle-Tested Wood Presets: (base_hex, dark_grain_hex, highlight_hex)
WOOD_PRESETS: Dict[str, Tuple[str, str, str]] = {
    "rich_walnut": ("#6A3D21", "#3D1F0D", "#8E5A35"),
    "natural_birch": ("#EAD7B8", "#C8AB82", "#F7ECDA"),
    "birch_plaque": ("#E4C59E", "#BD9669", "#F4DFC2"),
    "walnut_inlay": ("#552D16", "#2E1508", "#754325"),
    "honey_oak": ("#BF7E40", "#824E1E", "#DDA364"),
    "rustic_cherry": ("#893E2D", "#511E13", "#B4624B"),
    "driftwood_sage": ("#5B6B60", "#38463D", "#7F9184"),
    "charcoal_ash": ("#2C2928", "#161414", "#474340"),
    "warm_cream": ("#F6EBD8", "#D9C3A2", "#FFF8EC"),
    "champagne_gold": ("#E0B970", "#AD843D", "#F4DA9E"),
}


def hex_to_rgb(h: str) -> Tuple[int, int, int]:
    s = h.strip().lstrip("#")
    if len(s) != 6:
        raise ValueError(f"Expected 6-digit HEX color, got: {h!r}")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def load_mask_u8(path: Path, threshold: int = 127) -> np.ndarray:
    """Load alpha channel (if RGBA/LA) or luminance from PNG/JPG as binary/gray uint8."""
    im = Image.open(path)
    if im.mode in ("RGBA", "LA"):
        alpha = np.asarray(im.split()[-1], dtype=np.uint8)
        return alpha
    gray = np.asarray(im.convert("L"), dtype=np.uint8)
    return np.where(gray >= threshold, 255, 0).astype(np.uint8)


def _fit_contour_bspline(
    pts_xy: np.ndarray,
    scale: float,
    smooth_factor: float = 1.8,
    corner_angle_deg: float = 52.0,
    corner_stride: int = 6,
) -> np.ndarray:
    """Fit corner-preserving piecewise cubic B-splines to a closed contour."""
    n = len(pts_xy)
    if n < 10:
        return np.round(pts_xy * scale).astype(np.int32)

    pts = pts_xy.astype(np.float64)
    stride = max(2, min(corner_stride, n // 4))
    prev_v = pts - np.roll(pts, stride, axis=0)
    next_v = np.roll(pts, -stride, axis=0) - pts
    n1 = np.linalg.norm(prev_v, axis=1) + 1e-8
    n2 = np.linalg.norm(next_v, axis=1) + 1e-8
    cos_a = np.clip(np.sum(prev_v * next_v, axis=1) / (n1 * n2), -1.0, 1.0)
    angles = np.degrees(np.arccos(cos_a))

    # Non-max suppression on sharp turning angles (e.g. heart top dip & bottom V-tip)
    corners: List[int] = []
    win = stride
    for idx in range(n):
        if angles[idx] >= corner_angle_deg:
            local = [angles[(idx + k) % n] for k in range(-win, win + 1)]
            if angles[idx] >= max(local):
                if not corners or (idx - corners[-1]) >= win:
                    corners.append(idx)

    if len(corners) >= 2:
        out_segments: List[np.ndarray] = []
        for ci in range(len(corners)):
            i0 = corners[ci]
            i1 = corners[(ci + 1) % len(corners)]
            if i1 > i0:
                seg = pts[i0 : i1 + 1]
            else:
                seg = np.vstack([pts[i0:], pts[: i1 + 1]])
            if len(seg) < 6:
                out_segments.append(seg * scale)
                continue
            try:
                k_deg = min(3, len(seg) - 1)
                tck, _ = splprep(
                    [seg[:, 0], seg[:, 1]],
                    s=float(len(seg)) * smooth_factor,
                    per=False,
                    k=k_deg,
                )
                u_fine = np.linspace(0.0, 1.0, max(32, len(seg) * 4), endpoint=False)
                xs, ys = splev(u_fine, tck)
                seg_hi = np.column_stack([xs, ys]) * scale
                seg_hi[0] = seg[0] * scale
                out_segments.append(seg_hi)
            except Exception:
                out_segments.append(seg[:-1] * scale)
        return np.round(np.vstack(out_segments)).astype(np.int32)

    # Smooth closed loop with periodic cubic B-spline
    try:
        closed = np.vstack([pts, pts[0]])
        tck, _ = splprep(
            [closed[:, 0], closed[:, 1]],
            s=float(n) * smooth_factor,
            per=True,
            k=3,
        )
        u_fine = np.linspace(0.0, 1.0, max(96, n * 4), endpoint=False)
        xs, ys = splev(u_fine, tck)
        return np.round(np.column_stack([xs, ys]) * scale).astype(np.int32)
    except Exception:
        return np.round(pts * scale).astype(np.int32)


def smooth_mask_bspline(
    mask_u8: np.ndarray,
    target_size: Optional[Tuple[int, int]] = None,
    supersample: int = 4,
    smooth_factor: float = 1.8,
    corner_angle_deg: float = 52.0,
    min_area: float = 80.0,
    expand_px: int = 0,
) -> np.ndarray:
    """Convert a rough binary/alpha mask into a 4x-supersampled vector-smooth anti-aliased mask."""
    src_h, src_w = mask_u8.shape[:2]
    out_w, out_h = target_size if target_size else (src_w, src_h)

    bin_u8 = (mask_u8 >= 128).astype(np.uint8) * 255
    if expand_px != 0:
        r = abs(int(expand_px))
        kern = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
        bin_u8 = cv2.dilate(bin_u8, kern) if expand_px > 0 else cv2.erode(bin_u8, kern)

    contours, hierarchy = cv2.findContours(bin_u8, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    hi_w = out_w * supersample
    hi_h = out_h * supersample
    sx = hi_w / float(src_w)
    sy = hi_h / float(src_h)
    scale_vec = np.array([sx, sy], dtype=np.float64)

    canvas_hi = np.zeros((hi_h, hi_w), dtype=np.uint8)
    if not contours or hierarchy is None:
        return np.zeros((out_h, out_w), dtype=np.uint8)

    hier = hierarchy[0]
    # Pass 1: outer boundaries (parent < 0)
    for idx, cnt in enumerate(contours):
        if hier[idx][3] < 0 and cv2.contourArea(cnt) >= min_area:
            pts = cnt[:, 0, :].astype(np.float64)
            poly = _fit_contour_bspline(
                pts, scale=1.0, smooth_factor=smooth_factor, corner_angle_deg=corner_angle_deg
            )
            poly_hi = np.round(poly.astype(np.float64) * scale_vec).astype(np.int32)
            cv2.fillPoly(canvas_hi, [poly_hi], 255, lineType=cv2.LINE_AA)

    # Pass 2: inner holes (parent >= 0)
    for idx, cnt in enumerate(contours):
        if hier[idx][3] >= 0 and cv2.contourArea(cnt) >= min_area:
            pts = cnt[:, 0, :].astype(np.float64)
            poly = _fit_contour_bspline(
                pts, scale=1.0, smooth_factor=smooth_factor, corner_angle_deg=corner_angle_deg
            )
            poly_hi = np.round(poly.astype(np.float64) * scale_vec).astype(np.int32)
            cv2.fillPoly(canvas_hi, [poly_hi], 0, lineType=cv2.LINE_AA)

    smooth_im = Image.fromarray(canvas_hi, mode="L").resize((out_w, out_h), Image.LANCZOS)
    return np.asarray(smooth_im, dtype=np.uint8)


def generate_hardwood_texture_rgb(
    width: int,
    height: int,
    base_hex: str,
    dark_hex: str,
    light_hex: str,
    vertical_grain: bool = False,
    supersample: int = 2,
    seed: int = 42,
) -> np.ndarray:
    """Synthesize native 300-DPI photorealistic hardwood grain (cathedral rings + fibers + pores)."""
    rng = np.random.default_rng(seed)
    tw = width * supersample
    th = height * supersample

    yy, xx = np.mgrid[0:th, 0:tw].astype(np.float32)
    u = xx / float(tw)
    v = yy / float(th)
    along, across = (v, u) if vertical_grain else (u, v)

    # Low-frequency organic warp field for natural cathedral wood arches
    low_noise = rng.normal(0.0, 1.0, size=(max(16, th // 64), max(16, tw // 64))).astype(np.float32)
    warp = cv2.resize(low_noise, (tw, th), interpolation=cv2.INTER_CUBIC)
    warp = cv2.GaussianBlur(warp, (0, 0), sigmaX=28.0 * supersample)

    ring_coord = across * 13.5 + 0.42 * np.sin(along * 3.4 + 0.7) + warp * 1.15
    rings = 0.5 + 0.5 * np.sin(ring_coord * 2.0 * np.pi)
    rings = np.power(np.clip(rings, 0.0, 1.0), 1.55)

    # Anisotropic fine wood fibers stretched along grain direction
    fib_raw = rng.normal(0.0, 1.0, size=(th, tw)).astype(np.float32)
    sx_f = (1.1 if vertical_grain else 18.0) * supersample
    sy_f = (18.0 if vertical_grain else 1.1) * supersample
    fibers = cv2.GaussianBlur(fib_raw, (0, 0), sigmaX=sx_f, sigmaY=sy_f)
    fibers = np.clip(fibers / (float(np.std(fibers)) + 1e-6) * 0.18 + 0.5, 0.0, 1.0)

    # Crisp subtle open hardwood pores
    pore_raw = rng.uniform(0.0, 1.0, size=(th, tw)).astype(np.float32)
    pores = (pore_raw > 0.986).astype(np.float32)
    pores = cv2.GaussianBlur(
        pores,
        (0, 0),
        sigmaX=(0.7 if vertical_grain else 3.8) * supersample,
        sigmaY=(3.8 if vertical_grain else 0.7) * supersample,
    )
    pores = np.clip(pores * 3.2, 0.0, 1.0)

    base = np.array(hex_to_rgb(base_hex), dtype=np.float32)
    dark = np.array(hex_to_rgb(dark_hex), dtype=np.float32)
    light = np.array(hex_to_rgb(light_hex), dtype=np.float32)

    tone = np.clip(0.52 * rings + 0.48 * fibers, 0.0, 1.0)[..., None]
    rgb = dark[None, None, :] * (1.0 - tone) + base[None, None, :] * tone
    hi_w = np.clip((tone - 0.58) / 0.42, 0.0, 1.0) * 0.48
    rgb = rgb * (1.0 - hi_w) + light[None, None, :] * hi_w
    rgb = rgb * (1.0 - pores[..., None] * 0.24) + dark[None, None, :] * (pores[..., None] * 0.24)

    hi_im = Image.fromarray(np.clip(rgb, 0.0, 255.0).astype(np.uint8), mode="RGB")
    if supersample > 1:
        hi_im = hi_im.resize((width, height), Image.LANCZOS)
    return np.asarray(hi_im, dtype=np.uint8)


def save_rgba(rgb: np.ndarray, alpha_u8: np.ndarray, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rgba = np.dstack([rgb, alpha_u8]).astype(np.uint8)
    Image.fromarray(rgba, mode="RGBA").save(out_path, "PNG", optimize=True)


def save_mask_rgba(alpha_u8: np.ndarray, out_path: Path, fill_rgb: Tuple[int, int, int] = (255, 255, 255)) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    h, w = alpha_u8.shape[:2]
    rgb = np.full((h, w, 3), fill_rgb, dtype=np.uint8)
    rgba = np.dstack([rgb, alpha_u8]).astype(np.uint8)
    Image.fromarray(rgba, mode="RGBA").save(out_path, "PNG", optimize=True)


def parse_size(text: Optional[str]) -> Optional[Tuple[int, int]]:
    if not text:
        return None
    parts = text.lower().replace(" ", "").split("x")
    if len(parts) != 2:
        raise ValueError(f"Expected WIDTHxHEIGHT (e.g. 1800x1800), got: {text!r}")
    return (int(parts[0]), int(parts[1]))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="4x B-Spline Vector-Smooth Mask Refiner & 300-DPI Procedural Hardwood Asset Builder"
    )
    parser.add_argument("--input-mask", type=Path, required=True, help="Input rough mask PNG (alpha or grayscale)")
    parser.add_argument("--smooth-mask-out", type=Path, help="Output vector-smooth RGBA white-on-transparent mask PNG")
    parser.add_argument("--wood-out", type=Path, help="Optional output 300-DPI textured wood RGBA PNG clipped to smooth mask")
    parser.add_argument("--target-size", type=str, default=None, help="Target WIDTHxHEIGHT (e.g. 1800x1800)")
    parser.add_argument("--supersample", type=int, default=4, help="Spline rasterization supersample factor (default: 4)")
    parser.add_argument("--smooth-factor", type=float, default=1.8, help="Cubic B-spline smoothing weight (default: 1.8)")
    parser.add_argument("--corner-angle", type=float, default=52.0, help="Corner preservation turning angle in degrees (default: 52)")
    parser.add_argument("--expand-px", type=int, default=0, help="Dilate (+N) or erode (-N) mask before spline tracing (e.g. +3 for photo under-rim tuck)")
    parser.add_argument("--wood-preset", choices=sorted(WOOD_PRESETS.keys()), default="rich_walnut", help="Built-in 300-DPI hardwood preset")
    parser.add_argument("--wood-colors", nargs=3, metavar=("BASE_HEX", "DARK_HEX", "LIGHT_HEX"), help="Custom wood HEX trio overriding --wood-preset")
    parser.add_argument("--vertical-grain", action="store_true", help="Orient wood fibers vertically (default: horizontal)")
    parser.add_argument("--seed", type=int, default=42, help="Deterministic RNG seed for wood texture")
    parser.add_argument("--list-presets", action="store_true", help="Print available wood presets and exit")
    args = parser.parse_args()

    if args.list_presets:
        for name, (b, d, l) in sorted(WOOD_PRESETS.items()):
            print(f"{name:16s}  base={b}  dark={d}  light={l}")
        return 0

    raw_mask = load_mask_u8(args.input_mask)
    tgt_size = parse_size(args.target_size)
    smooth_a = smooth_mask_bspline(
        raw_mask,
        target_size=tgt_size,
        supersample=max(1, args.supersample),
        smooth_factor=args.smooth_factor,
        corner_angle_deg=args.corner_angle,
        expand_px=args.expand_px,
    )

    if args.smooth_mask_out:
        save_mask_rgba(smooth_a, args.smooth_mask_out)
        print(f"[OK] Saved vector-smooth mask ({smooth_a.shape[1]}x{smooth_a.shape[0]}): {args.smooth_mask_out}")

    if args.wood_out:
        if args.wood_colors:
            b_hex, d_hex, l_hex = args.wood_colors
        else:
            b_hex, d_hex, l_hex = WOOD_PRESETS[args.wood_preset]
        h, w = smooth_a.shape[:2]
        wood_rgb = generate_hardwood_texture_rgb(
            w, h, b_hex, d_hex, l_hex, vertical_grain=args.vertical_grain, supersample=2, seed=args.seed
        )
        save_rgba(wood_rgb, smooth_a, args.wood_out)
        print(f"[OK] Saved 300-DPI hardwood RGBA ({w}x{h}, preset={args.wood_preset}): {args.wood_out}")

    if not args.smooth_mask_out and not args.wood_out:
        print("[WARN] Neither --smooth-mask-out nor --wood-out specified; dry-run spline trace succeeded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
