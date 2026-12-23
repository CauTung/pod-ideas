"""Generate painterly watercolor brush-cloud 8-bit alpha clipping masks for
Printway 3.35" x 2.1" 2-sided metal wallet insert cards (1022 x 1288 px @ 300 DPI).

Layouts generated into assets/watercolor/:
  - 1_Photo  : mask_1_Photo_1.png
  - 2_Photos : mask_2_Photos_1.png, mask_2_Photos_2.png
  - 4_Photos : mask_4_Photos_1.png .. mask_4_Photos_4.png
  - 6_Photos : mask_6_Photos_1.png .. mask_6_Photos_6.png
Plus:
  - watercolor_spec.json (exact slot bounding boxes for pixel-exact cover placement in JSX)
  - _debug_alpha_*.png   (quick alpha silhouette checks — NOT placed in PSD)

Mask engineering:
  - Neutral opaque RGB (220, 220, 220) with rich painterly 8-bit alpha so clipped customer
    photos naturally color every outer brush bloom, dry-brush dab, and splatter droplet.
  - Multi-octave domain-warped FBM value noise + stamped irregular watercolor dabs + layered
    translucent wash steps + crisp scattered paint flecks strictly inside Printway die-cut
    margins (x=18..1004, y=16..626), strictly alpha==0 for y>=644.
  - Zero-gap seamless interior blending: at every interior seam between lower-Z slot A and
    upper-Z slot B, A stays opaque past the seam while B ramps organically across an
    FBM-perturbed watercolor wash transition straddling the seam.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

CANVAS_W = 1022
CANVAS_H = 1288
FRONT_H = 644

# Safe die-cut bounds for FRONT card (Printway template)
BOUND_X0 = 18
BOUND_X1 = 1004
BOUND_Y0 = 16
BOUND_Y1 = 626

MASK_RGB = (220, 220, 220)


def _value_noise(h: int, w: int, cell: int, rng: np.random.Generator) -> np.ndarray:
    """Generate smooth tile-free value noise in [0, 1] at wavelength `cell` px."""
    gh = max(2, int(math.ceil(h / cell)) + 2)
    gw = max(2, int(math.ceil(w / cell)) + 2)
    grid = rng.random((gh, gw), dtype=np.float32)
    img = Image.fromarray((grid * 255.0).astype(np.uint8), mode="L")
    up = img.resize((gw * cell, gh * cell), resample=Image.BICUBIC)
    arr = np.asarray(up, dtype=np.float32)[:h, :w] / 255.0
    return arr


def _fbm(
    h: int,
    w: int,
    octaves: List[Tuple[int, float]],
    rng: np.random.Generator,
) -> np.ndarray:
    """Weighted multi-octave FBM noise normalized to roughly [-1, 1]."""
    acc = np.zeros((h, w), dtype=np.float32)
    total_w = 0.0
    for cell, weight in octaves:
        acc += _value_noise(h, w, cell, rng) * weight
        total_w += weight
    acc /= max(total_w, 1e-6)
    acc = (acc - acc.mean()) / max(float(acc.std()) * 2.0, 1e-4)
    return np.clip(acc, -1.0, 1.0)


def _soft_edge_clamp(h: int, w: int) -> np.ndarray:
    """Smoothly fade alpha to 0 before Printway die-cut margins (no flat cut edges)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    left = np.clip((xx - BOUND_X0) / 14.0, 0.0, 1.0)
    right = np.clip((BOUND_X1 - xx) / 14.0, 0.0, 1.0)
    top = np.clip((yy - BOUND_Y0) / 14.0, 0.0, 1.0)
    bot = np.clip((BOUND_Y1 - yy) / 14.0, 0.0, 1.0)
    edge = np.minimum(np.minimum(left, right), np.minimum(top, bot))
    return edge * edge * (3.0 - 2.0 * edge)


def _draw_organic_dab(
    rng: np.random.Generator,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    angle: float,
    verts: int = 16,
) -> List[Tuple[float, float]]:
    """Create vertices for one irregular hand-painted watercolor brush dab."""
    ca = math.cos(angle)
    sa = math.sin(angle)
    phase1 = rng.uniform(0, 2.0 * math.pi)
    phase2 = rng.uniform(0, 2.0 * math.pi)
    pts: List[Tuple[float, float]] = []
    for i in range(verts):
        t = (2.0 * math.pi * i) / verts
        wobble = (
            1.0
            + 0.22 * math.sin(2.0 * t + phase1)
            + 0.16 * math.cos(3.0 * t + phase2)
            + rng.uniform(-0.14, 0.14)
        )
        lx = rx * wobble * math.cos(t)
        ly = ry * wobble * math.sin(t)
        pts.append((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca))
    return pts


def _rounded_rect_sdf(
    yy: np.ndarray,
    xx: np.ndarray,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    radius: float,
) -> np.ndarray:
    """Signed distance function for a rounded rectangle (negative inside)."""
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    hx = (x1 - x0) * 0.5 - radius
    hy = (y1 - y0) * 0.5 - radius
    dx = np.abs(xx - cx) - hx
    dy = np.abs(yy - cy) - hy
    outside = np.hypot(np.maximum(dx, 0.0), np.maximum(dy, 0.0))
    inside = np.minimum(np.maximum(dx, dy), 0.0)
    return outside + inside - radius


def _build_master_cloud(
    layout_name: str,
    seed: int,
    core_boxes: List[Tuple[float, float, float, float]],
    base_rect: Tuple[float, float, float, float],
    corner_radius: float,
    lobe_centers: List[Tuple[float, float, float, float]],
) -> np.ndarray:
    """Build cohesive painterly watercolor cloud alpha (FRONT_H x CANVAS_W float32 in [0,1])."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:FRONT_H, 0:CANVAS_W].astype(np.float32)

    # 1. Domain-warped FBM fields (big lobes + medium blooms + fine bristle texture)
    warp_x = _fbm(FRONT_H, CANVAS_W, [(120, 0.6), (56, 0.3), (24, 0.1)], rng) * 32.0
    warp_y = _fbm(FRONT_H, CANVAS_W, [(120, 0.6), (56, 0.3), (24, 0.1)], rng) * 32.0
    fine_n = _fbm(FRONT_H, CANVAS_W, [(38, 0.45), (16, 0.35), (7, 0.20)], rng)
    micro_n = _fbm(FRONT_H, CANVAS_W, [(12, 0.5), (5, 0.5)], rng)

    wx = xx + warp_x
    wy = yy + warp_y

    # 2. Union of base rounded rectangle + organic lobe ellipses hugging the photo grid
    sdf = _rounded_rect_sdf(wy, wx, *base_rect, radius=corner_radius)
    for lx, ly, lrx, lry in lobe_centers:
        d_el = (np.hypot((wx - lx) / lrx, (wy - ly) / lry) - 1.0) * min(lrx, lry)
        # Smooth union (polynomial smin)
        k = 42.0
        h_val = np.clip(0.5 + 0.5 * (d_el - sdf) / k, 0.0, 1.0)
        sdf = d_el * (1.0 - h_val) + sdf * h_val - k * h_val * (1.0 - h_val)

    # Perturb boundary with FBM for organic cloudy watercolor silhouettes
    sdf_noisy = sdf + fine_n * 30.0 + micro_n * 9.0

    # 3. Layered translucent watercolor wash steps (creates rich cloudy blooms like reference)
    def step_layer(edge_px: float, feather: float) -> np.ndarray:
        return np.clip((edge_px - sdf_noisy) / feather, 0.0, 1.0)

    wash_outer = step_layer(28.0, 13.0) * 0.24
    wash_mid1 = step_layer(14.0, 12.0) * 0.34
    wash_mid2 = step_layer(2.0, 10.0) * 0.48
    wash_core = step_layer(-14.0, 9.0) * 1.00

    # Gentle mottling (real wet-on-wet watercolor pigment pooling, never muddy holes)
    pigment_pool = np.clip(0.72 + 0.38 * fine_n + 0.16 * micro_n, 0.28, 1.15)
    base_alpha = 1.0 - (1.0 - np.clip(wash_outer * pigment_pool, 0.0, 0.85)) * \
                 (1.0 - np.clip(wash_mid1 * pigment_pool, 0.0, 0.92)) * \
                 (1.0 - np.clip(wash_mid2 * pigment_pool, 0.0, 0.96)) * \
                 (1.0 - wash_core)

    # 4. Stamp hundreds of irregular watercolor brush dabs along the perimeter ring
    band_mask = (sdf > -34.0) & (sdf < 44.0)
    by, bx = np.where(band_mask)
    dab_canvas = Image.new("L", (CANVAS_W, FRONT_H), 0)
    dab_draw = ImageDraw.Draw(dab_canvas)

    # Pass A: larger soft wet-on-wet bloom dabs (outer misty cloud halo)
    n_large = 200 if layout_name == "6_Photos" else 170
    idxs = rng.integers(0, len(bx), size=n_large)
    for idx in idxs:
        px = float(bx[idx]) + rng.uniform(-10, 10)
        py = float(by[idx]) + rng.uniform(-10, 10)
        rx = rng.uniform(22, 52)
        ry = rng.uniform(15, 36)
        ang = rng.uniform(0, math.pi)
        val = int(rng.integers(65, 165))
        poly = _draw_organic_dab(rng, px, py, rx, ry, ang, verts=16)
        dab_draw.polygon(poly, fill=val)

    dab_soft = np.asarray(dab_canvas.filter(ImageFilter.GaussianBlur(radius=4.5)), dtype=np.float32) / 255.0

    # Pass B: medium layered brush dabs (authentic hand-painted edge texture)
    dab_mid_img = Image.new("L", (CANVAS_W, FRONT_H), 0)
    dm = ImageDraw.Draw(dab_mid_img)
    n_med = 230
    idxs2 = rng.integers(0, len(bx), size=n_med)
    for idx in idxs2:
        px = float(bx[idx]) + rng.uniform(-14, 14)
        py = float(by[idx]) + rng.uniform(-14, 14)
        rx = rng.uniform(11, 27)
        ry = rng.uniform(8, 20)
        ang = rng.uniform(0, math.pi)
        val = int(rng.integers(95, 225))
        poly = _draw_organic_dab(rng, px, py, rx, ry, ang, verts=14)
        dm.polygon(poly, fill=val)

    dab_mid = np.asarray(dab_mid_img.filter(ImageFilter.GaussianBlur(radius=1.6)), dtype=np.float32) / 255.0
    dab_mid *= np.clip(0.78 + 0.36 * micro_n, 0.35, 1.0)
    dab_soft *= np.clip(0.78 + 0.36 * fine_n, 0.30, 1.0)

    # Combine wash + painterly dabs
    alpha = np.maximum(base_alpha, dab_soft * 0.58)
    alpha = np.clip(alpha + dab_mid * 0.36 * (1.0 - alpha * 0.65), 0.0, 1.0)

    # 5. Subtle dry-brush feathering strictly along the outer translucent fringe only
    speckle_zone = (alpha > 0.04) & (alpha < 0.58)
    speckle_noise = _fbm(FRONT_H, CANVAS_W, [(10, 0.55), (4, 0.45)], rng)
    cutout_factor = np.clip(0.88 + 0.30 * speckle_noise, 0.30, 1.15)
    alpha = np.where(speckle_zone, np.clip(alpha * cutout_factor, 0.0, 1.0), alpha)

    # 6. Crisp scattered watercolor splatter droplets around the outer perimeter
    splatter_band = (sdf > 14.0) & (sdf < 70.0)
    sy, sx = np.where(splatter_band)
    splat_img = Image.new("L", (CANVAS_W, FRONT_H), 0)
    sd = ImageDraw.Draw(splat_img)
    n_splats = 96 if layout_name in ("4_Photos", "6_Photos") else 78
    if len(sx) > 0:
        s_idxs = rng.integers(0, len(sx), size=n_splats)
        for idx in s_idxs:
            px = float(sx[idx]) + rng.uniform(-6, 6)
            py = float(sy[idx]) + rng.uniform(-6, 6)
            if not (BOUND_X0 + 10 <= px <= BOUND_X1 - 10 and BOUND_Y0 + 10 <= py <= BOUND_Y1 - 10):
                continue
            r = rng.uniform(1.6, 5.2)
            if rng.random() < 0.70:
                r = rng.uniform(1.5, 3.6)
            a_val = int(rng.integers(155, 250))
            if rng.random() < 0.35:
                poly = _draw_organic_dab(rng, px, py, r * 1.25, r * 0.9, rng.uniform(0, math.pi), verts=10)
                sd.polygon(poly, fill=a_val)
            else:
                sd.ellipse((px - r, py - r, px + r, py + r), fill=a_val)

    splat_arr = np.asarray(splat_img.filter(ImageFilter.GaussianBlur(radius=0.4)), dtype=np.float32) / 255.0
    alpha = np.maximum(alpha, splat_arr)

    # 7. Guarantee 100% opaque, blotch-free face-safe core (applied AFTER dabs & speckling!)
    core_layer = Image.new("L", (CANVAS_W, FRONT_H), 0)
    cd = ImageDraw.Draw(core_layer)
    for (cx0, cy0, cx1, cy1) in core_boxes:
        cd.rounded_rectangle((cx0, cy0, cx1, cy1), radius=56, fill=255)
    core_arr = np.asarray(core_layer.filter(ImageFilter.GaussianBlur(radius=18)), dtype=np.float32) / 255.0
    # Slight FBM organic wobble ONLY on the outer core rim (keeps interior 100% crisp)
    core_edge = np.clip((core_arr + fine_n * 0.14 - 0.18) / 0.56, 0.0, 1.0)
    core_solid = np.clip((core_arr - 0.48) / 0.25, 0.0, 1.0)
    alpha = np.maximum(alpha, np.maximum(core_edge, core_solid))

    # 8. Strictly clamp inside Printway die-cut margins with soft fade (no sharp cut edges)
    alpha *= _soft_edge_clamp(FRONT_H, CANVAS_W)
    alpha[alpha < 0.015] = 0.0
    return np.clip(alpha, 0.0, 1.0)


def _seam_transition_mask(
    coord: np.ndarray,
    seam_pos: float,
    blend_half_w: float,
    perturb: np.ndarray,
    keep_greater: bool,
) -> np.ndarray:
    """Organic FBM-perturbed watercolor ramp (0..1) across an interior seam."""
    d = (coord + perturb) - seam_pos
    t = np.clip((d + blend_half_w) / (2.0 * blend_half_w), 0.0, 1.0)
    # Smooth cubic ease
    t = t * t * (3.0 - 2.0 * t)
    return t if keep_greater else (1.0 - t)


def _build_layout_slots(
    layout_name: str,
    seed: int,
    master_cloud: np.ndarray,
) -> List[Tuple[int, np.ndarray]]:
    """Return list of (slot_num, alpha_float32[FRONT_H, CANVAS_W]) in exact bottom-to-top Z-order.

    Guarantees ZERO dark seam dips: lower-Z slot stays 1.0 well past the seam while
    upper-Z slot ramps organically from 0 -> 1 across the seam!
    """
    rng = np.random.default_rng(seed + 101)
    yy, xx = np.mgrid[0:FRONT_H, 0:CANVAS_W].astype(np.float32)
    perturb_v = _fbm(FRONT_H, CANVAS_W, [(72, 0.55), (30, 0.30), (13, 0.15)], rng) * 28.0
    perturb_h = _fbm(FRONT_H, CANVAS_W, [(72, 0.55), (30, 0.30), (13, 0.15)], rng) * 26.0

    # Extra organic dapple along seam ramps
    blend_hw = 38.0  # ~76 px painterly blend width straddling each seam

    if layout_name == "1_Photo":
        return [(1, master_cloud.copy())]

    if layout_name == "2_Photos":
        seam_x = 511.0
        # Slot 1 (Left, lower Z): stays 1.0 past seam to x=549, then fades to 0
        # Slot 2 (Right, upper Z): ramps 0 -> 1 across x=473..549
        s1 = master_cloud.copy()
        s2 = master_cloud * _seam_transition_mask(xx, seam_x, blend_hw, perturb_v, keep_greater=True)
        # Trim invisible far tail of s1 beyond x=585 so its bbox stays tight & logical
        s1 *= _seam_transition_mask(xx, seam_x + 42.0, 26.0, perturb_v, keep_greater=False)
        return [(1, s1), (2, s2)]

    if layout_name == "4_Photos":
        seam_x = 511.0
        seam_y = 320.0
        # Z-order bottom-to-top: 1 (TL), 2 (TR), 3 (BL), 4 (BR)
        # Row 1 extends +40px below seam_y so Row 2 covers it with zero gap
        row1_keep = _seam_transition_mask(yy, seam_y + 42.0, 26.0, perturb_h, keep_greater=False)
        row2_ramp = _seam_transition_mask(yy, seam_y, blend_hw, perturb_h, keep_greater=True)

        left_keep = _seam_transition_mask(xx, seam_x + 42.0, 26.0, perturb_v, keep_greater=False)
        right_ramp = _seam_transition_mask(xx, seam_x, blend_hw, perturb_v, keep_greater=True)

        s1 = master_cloud * row1_keep * left_keep
        s2 = master_cloud * row1_keep * right_ramp
        s3 = master_cloud * row2_ramp * left_keep
        s4 = master_cloud * row2_ramp * right_ramp
        return [(1, s1), (2, s2), (3, s3), (4, s4)]

    if layout_name == "6_Photos":
        sx1, sx2 = 348.0, 674.0
        sy = 320.0
        # Z-order bottom-to-top: Row 1 (1, 2, 3), Row 2 (4, 5, 6)
        row1_keep = _seam_transition_mask(yy, sy + 40.0, 24.0, perturb_h, keep_greater=False)
        row2_ramp = _seam_transition_mask(yy, sy, 34.0, perturb_h, keep_greater=True)

        # Horizontal: col 1 extends past sx1, col 2 ramps over col 1 & extends past sx2, col 3 ramps over col 2
        col1 = _seam_transition_mask(xx, sx1 + 40.0, 24.0, perturb_v, keep_greater=False)
        col2 = _seam_transition_mask(xx, sx1, 34.0, perturb_v, keep_greater=True) * \
               _seam_transition_mask(xx, sx2 + 40.0, 24.0, perturb_v, keep_greater=False)
        col3 = _seam_transition_mask(xx, sx2, 34.0, perturb_v, keep_greater=True)

        return [
            (1, master_cloud * row1_keep * col1),
            (2, master_cloud * row1_keep * col2),
            (3, master_cloud * row1_keep * col3),
            (4, master_cloud * row2_ramp * col1),
            (5, master_cloud * row2_ramp * col2),
            (6, master_cloud * row2_ramp * col3),
        ]

    raise ValueError(f"Unknown layout: {layout_name}")


def _save_mask_png(alpha_front: np.ndarray, out_path: Path) -> List[int]:
    """Embed front-half alpha onto full 1022x1288 RGBA PNG (y>=644 strictly alpha==0)."""
    full = np.zeros((CANVAS_H, CANVAS_W, 4), dtype=np.uint8)
    full[:, :, 0] = MASK_RGB[0]
    full[:, :, 1] = MASK_RGB[1]
    full[:, :, 2] = MASK_RGB[2]
    a_u8 = np.clip(np.rint(alpha_front * 255.0), 0, 255).astype(np.uint8)
    a_u8[a_u8 < 4] = 0
    full[:FRONT_H, :, 3] = a_u8

    img = Image.fromarray(full, mode="RGBA")
    img.save(out_path, "PNG", optimize=True)
    bbox = img.getbbox()
    if bbox is None:
        raise RuntimeError(f"Empty mask generated: {out_path}")
    return list(bbox)


def _save_debug_composite(layout_name: str, slots: List[Tuple[int, np.ndarray]], out_dir: Path) -> None:
    """Save a quick visual alpha-on-dark check to verify seams & droplets mathematically."""
    comp_alpha = np.zeros((FRONT_H, CANVAS_W), dtype=np.float32)
    colors = [
        (215, 130, 120), (130, 185, 215), (210, 195, 130),
        (145, 200, 150), (185, 145, 210), (225, 165, 115),
    ]
    rgb = np.full((FRONT_H, CANVAS_W, 3), 26.0, dtype=np.float32)
    for idx, (_n, sa) in enumerate(slots):
        c = np.array(colors[idx % len(colors)], dtype=np.float32)
        rgb = rgb * (1.0 - sa[:, :, None]) + c[None, None, :] * sa[:, :, None]
        comp_alpha = 1.0 - (1.0 - comp_alpha) * (1.0 - sa)

    # Check minimum interior alpha inside safe zone to confirm ZERO dark seam dips
    safe_slice = comp_alpha[165:475, 210:812]
    min_safe = float(safe_slice.min())
    out = np.clip(rgb, 0, 255).astype(np.uint8)
    Image.fromarray(out, mode="RGB").save(out_dir / f"_debug_seams_{layout_name}.png")
    print(f"  [CHECK] {layout_name}: min safe-core alpha={min_safe:.4f} (should be >= 0.99)")


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    out_dir = base_dir / "assets" / "watercolor"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Clean stale masks if regenerating
    for old_f in out_dir.glob("*.png"):
        old_f.unlink()

    configs: Dict[str, Dict[str, Any]] = {
        "1_Photo": {
            "seed": 20261223,
            "base_rect": (118, 92, 904, 540),
            "corner_radius": 90.0,
            "core_boxes": [(148, 108, 874, 502)],
            "lobe_centers": [
                (252, 146, 148, 72), (511, 120, 185, 62), (770, 146, 148, 72),
                (170, 320, 92, 124), (852, 320, 92, 124),
                (268, 494, 152, 68), (511, 514, 196, 62), (754, 494, 152, 68),
            ],
        },
        "2_Photos": {
            "seed": 20261224,
            "base_rect": (112, 96, 910, 536),
            "corner_radius": 84.0,
            "core_boxes": [(126, 114, 492, 500), (530, 114, 896, 500)],
            "lobe_centers": [
                (300, 134, 178, 64), (722, 134, 178, 64), (511, 152, 112, 58),
                (154, 320, 86, 130), (868, 320, 86, 130),
                (300, 504, 175, 64), (722, 504, 175, 64), (511, 488, 120, 58),
            ],
        },
        "4_Photos": {
            "seed": 20261225,
            "base_rect": (114, 92, 908, 540),
            "corner_radius": 78.0,
            "core_boxes": [
                (136, 108, 490, 304), (532, 108, 886, 304),
                (136, 336, 490, 510), (532, 336, 886, 510),
            ],
            "lobe_centers": [
                (290, 128, 165, 62), (732, 128, 165, 62), (511, 140, 118, 56),
                (148, 232, 78, 98), (874, 232, 78, 98),
                (148, 404, 78, 98), (874, 404, 78, 98),
                (290, 506, 165, 62), (732, 506, 165, 62), (511, 502, 124, 58),
            ],
        },
        "6_Photos": {
            "seed": 20261226,
            "base_rect": (104, 90, 918, 542),
            "corner_radius": 72.0,
            "core_boxes": [
                (118, 106, 338, 302), (364, 106, 658, 302), (684, 106, 904, 302),
                (118, 336, 338, 514), (364, 336, 658, 514), (684, 336, 904, 514),
            ],
            # Hug the 3x2 silhouettes organically like the uploaded reference
            "lobe_centers": [
                (226, 122, 128, 56), (511, 116, 144, 58), (796, 122, 128, 56),
                (132, 224, 74, 88), (890, 224, 74, 88),
                (132, 410, 74, 88), (890, 410, 74, 88),
                (226, 512, 130, 56), (511, 518, 148, 58), (796, 512, 130, 56),
            ],
        },
    }

    spec: Dict[str, Any] = {
        "canvas": [CANVAS_W, CANVAS_H],
        "dpi": 300,
        "layouts": {},
    }

    for layout_name, cfg in configs.items():
        master = _build_master_cloud(
            layout_name=layout_name,
            seed=cfg["seed"],
            core_boxes=cfg["core_boxes"],
            base_rect=cfg["base_rect"],
            corner_radius=cfg["corner_radius"],
            lobe_centers=cfg["lobe_centers"],
        )
        slots = _build_layout_slots(layout_name, cfg["seed"], master)
        _save_debug_composite(layout_name, slots, out_dir)

        slots_meta: List[Dict[str, Any]] = []
        for slot_num, alpha_arr in slots:
            fn = f"mask_{layout_name}_{slot_num}.png"
            bbox = _save_mask_png(alpha_arr, out_dir / fn)
            slots_meta.append({
                "n": slot_num,
                "mask_file": fn,
                "bbox": bbox,
                # Slightly higher vertical focus keeps kids' heads safely centered in core
                "focus_y": 0.44 if layout_name in ("1_Photo", "2_Photos") else 0.42,
            })

        spec["layouts"][layout_name] = {"slots": slots_meta}
        print(f"[WATERCOLOR] {layout_name}: generated {len(slots_meta)} mask(s)")

    spec_path = out_dir / "watercolor_spec.json"
    spec_path.write_text(json.dumps(spec, indent=2), encoding="utf-8")
    print(f"[SPEC] Saved {spec_path}")


if __name__ == "__main__":
    main()
