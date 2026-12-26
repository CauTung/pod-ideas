#!/usr/bin/env python3
"""Vector-Smooth Spline-Traced 3D-Relief Wooden Assets (Native 300 DPI)
for Heart & Infinity Wooden Car Visor Clip matching D:\\Phương\\car visor.psd
(1800 x 1800 px @ 300 DPI, SAFE ZONE 76..1724).

Rebuilds the approved concept_v3_walnut_3d_relief.png organic calligraphic
silhouette with:
  1. Corner-preserving cubic B-spline tracing (scipy.interpolate.splprep)
     at 4x supersampling (7200 x 7200 px -> Lanczos 1800 x 1800 px).
     -> ZERO sawtooth edges, ZERO bokeh bites, ZERO perspective double-edge haze!
  2. Native 300 DPI photorealistic hardwood grain engine (3600 x 3600 -> 1800 x 1800)
     with organic cathedral rings, crisp 1-3 px fibers & open hardwood pores.
     -> ZERO blurry upscaled AI wood grain!
  3. Separate modular layers (Wood_Base_Plaque + Wood_Calligraphic_Ribbon)
     so Photoshop applies crisp live 3D Bevel & Emboss + Drop Shadow + Laser Edge!

Unicode-safe: uses PIL for all image reads/writes (never cv2.imread/imwrite).
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from psd_tools import PSDImage
from scipy.interpolate import splprep, splev

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
ASSETS = HERE / "assets"
SAMPLES = HERE / "sample_photos"
VENDOR_PSD = Path(r"D:\Phương\car visor.psd")
CONCEPT_V3 = PROJ / "02_concepts" / "concept_v3_walnut_3d_relief.png"

OUT_SIZE = 1800
SS = 4                 # 7200x7200 vector-smooth rasterization -> Lanczos 1800x1800
TEX_SIZE = 3600        # 2x native texture resolution -> Lanczos 1800x1800
TARGET_PLAQUE_W = 1510.0  # X ≈ 145..1655 inside SAFE ZONE 76..1724

# 6 Pixel-Locked v3 3D-Relief Colorways:
# (slug, label, body_base, body_dark, body_light, rib_base, rib_dark, rib_light, text_hex, is_recessed)
COLORWAYS = [
    ("01_RichWalnut_Birch",    "01 Rich Walnut & Birch",   "#6A3D21", "#3D1F0D", "#8E5A35", "#EAD7B8", "#C8AB82", "#F7ECDA", "#F6EAD5", False),
    ("02_Birch_Walnut",        "02 Birch & Walnut",        "#E4C59E", "#BD9669", "#F4DFC2", "#552D16", "#2E1508", "#754325", "#4E2812", True),
    ("03_HoneyOak_Cream",      "03 Honey Oak & Cream",     "#BF7E40", "#824E1E", "#DDA364", "#F6EBD8", "#D9C3A2", "#FFF8EC", "#FAF1E2", False),
    ("04_RusticCherry_Cream",  "04 Rustic Cherry & Cream", "#893E2D", "#511E13", "#B4624B", "#F3E4D7", "#D4BAAB", "#FFF5EC", "#F8ECE2", False),
    ("05_DriftwoodSage_Ivory", "05 Driftwood Sage",        "#5B6B60", "#38463D", "#7F9184", "#EFE8DB", "#CCC2AE", "#FAF6EE", "#F4EFE4", False),
    ("06_CharcoalAsh_Gold",    "06 Charcoal Ash & Gold",   "#2C2928", "#161414", "#474340", "#E0B970", "#AD843D", "#F4DA9E", "#E8C680", False),
]


def hex_to_rgb(h: str) -> Tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def ensure_vendor_guides() -> None:
    k_path = ASSETS / "template_khung.png"
    p_path = ASSETS / "template_preview.png"
    if k_path.exists() and p_path.exists():
        return
    ASSETS.mkdir(parents=True, exist_ok=True)
    psd = PSDImage.open(VENDOR_PSD)
    for lyr in psd.descendants():
        if lyr.kind == "pixel" and lyr.name in ("Khung", "Preview"):
            im = lyr.composite(viewport=(0, 0, psd.width, psd.height))
            im.save(ASSETS / f"template_{lyr.name.lower()}.png", "PNG")


# ---------------------------------------------------------------------------
# 1. Source Mask Extraction (from concept_v3_walnut_3d_relief.png)
# ---------------------------------------------------------------------------

def extract_raw_shapes_2048(rgb: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (raw_plaque, raw_heart_open, raw_ribbon) binary uint8 masks at 2048x2048."""
    H, W = rgb.shape[:2]
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
    L, a, b = lab[:, :, 0], lab[:, :, 1], lab[:, :, 2]
    S = hsv[:, :, 1]

    # Outer walnut silhouette excluding taupe visor & silver top clip
    warm = ((a >= 134.5) & (b >= 141.0) & (S >= 78.0)) | ((a >= 137.0) & (S >= 60.0))
    m_warm = warm.astype(np.uint8) * 255
    m_warm = cv2.morphologyEx(m_warm, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)), iterations=2)
    m_warm = cv2.morphologyEx(m_warm, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)), iterations=1)
    num, labels, stats, _ = cv2.connectedComponentsWithStats(m_warm)
    largest = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    m_wood_cc = (labels == largest).astype(np.uint8) * 255
    ff = m_wood_cc.copy()
    cv2.floodFill(ff, np.zeros((H + 2, W + 2), np.uint8), (0, 0), 128)
    raw_plaque = (ff != 128).astype(np.uint8) * 255
    raw_plaque = cv2.erode(raw_plaque, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)), iterations=1)

    # Calligraphic birch ribbon seed (single largest bright wood component inside plaque)
    bright_wood = (raw_plaque > 0) & (L >= 165.0) & (a <= 137.8) & (b >= 134.0) & (b <= 156.5)
    bw_u8 = bright_wood.astype(np.uint8) * 255
    n, lb, st, _ = cv2.connectedComponentsWithStats(bw_u8)
    rib_id = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    ribbon_seed = (lb == rib_id).astype(np.uint8) * 255

    # Closed heart photo opening using verified bottom-V dark walnut bevel barrier
    barrier = cv2.dilate(ribbon_seed, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    cv2.line(barrier, (900, 1394), (1140, 1308), 255, 6)
    outer_ring = cv2.subtract(
        cv2.dilate(raw_plaque, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))),
        cv2.erode(raw_plaque, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))),
    )
    barrier = cv2.bitwise_or(barrier, outer_ring)
    ff_h = barrier.copy()
    cv2.floodFill(ff_h, np.zeros((H + 2, W + 2), np.uint8), (1010, 920), 128)
    if ff_h[0, 0] == 128:
        raise RuntimeError("Heart interior flood-fill leaked outside plaque!")
    heart_rough = (ff_h == 128).astype(np.uint8) * 255
    nh, lh, sh, _ = cv2.connectedComponentsWithStats(heart_rough)
    heart_rough = (lh == (1 + int(np.argmax(sh[1:, cv2.CC_STAT_AREA])))).astype(np.uint8) * 255

    # Peel inner dark walnut bevel rim so opening matches real inner heart edge cleanly
    dist_to_bar = cv2.distanceTransform(heart_rough, cv2.DIST_L2, 5)
    is_dark_walnut = (L <= 112.0) & (a >= 137.5) & (b >= 141.0)
    walnut_rim = ((heart_rough > 0) & (dist_to_bar <= 34.0) & is_dark_walnut).astype(np.uint8) * 255
    walnut_rim = cv2.morphologyEx(walnut_rim, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    heart_trim = cv2.bitwise_and(heart_rough, cv2.bitwise_not(walnut_rim))
    nh2, lh2, sh2, _ = cv2.connectedComponentsWithStats(heart_trim)
    heart_open = (lh2 == (1 + int(np.argmax(sh2[1:, cv2.CC_STAT_AREA])))).astype(np.uint8) * 255
    heart_open = cv2.morphologyEx(heart_open, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    ff2 = heart_open.copy()
    cv2.floodFill(ff2, np.zeros((H + 2, W + 2), np.uint8), (0, 0), 128)
    heart_open = (ff2 != 128).astype(np.uint8) * 255

    # Recover softer anti-aliased edge + thin tapered tails of ribbon (never inside heart or text pockets)
    near_ring = cv2.dilate(ribbon_seed, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (33, 33)))
    text_excl = np.zeros((H, W), np.uint8)
    cv2.rectangle(text_excl, (375, 395), (815, 650), 255, -1)
    cv2.rectangle(text_excl, (430, 1380), (945, 1665), 255, -1)
    cv2.rectangle(text_excl, (1125, 1365), (1685, 1665), 255, -1)

    rib_cand = (
        (raw_plaque > 0)
        & (near_ring > 0)
        & (heart_open == 0)
        & (text_excl == 0)
        & (L >= 134.0)
        & (a <= 139.5)
        & (b >= 132.0)
        & (b <= 159.0)
    )
    raw_ribbon = (rib_cand | ((ribbon_seed > 0) & (heart_open == 0))).astype(np.uint8) * 255
    # Fill microscopic hairlines/pores inside ribbon without thickening tapered tips
    raw_ribbon = cv2.morphologyEx(raw_ribbon, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    nr, lr, sr, _ = cv2.connectedComponentsWithStats(raw_ribbon)
    r_clean = np.zeros_like(raw_ribbon)
    for i in range(1, nr):
        if sr[i, cv2.CC_STAT_AREA] >= 120:
            r_clean[lr == i] = 255
    # Keep ribbon strictly continuous (remove any stray tiny bokeh island inside heart wall)
    return raw_plaque, heart_open, r_clean


# ---------------------------------------------------------------------------
# 2. Corner-Preserving Cubic B-Spline Smoothing (7200 x 7200 -> 1800 x 1800)
# ---------------------------------------------------------------------------

def resample_closed_by_arclen(pts: np.ndarray, ds: float = 2.0) -> np.ndarray:
    """Resample a closed 2D polyline (N, 2) at uniform arc-length spacing ds."""
    closed = np.vstack([pts, pts[0]])
    segs = np.diff(closed, axis=0)
    lens = np.hypot(segs[:, 0], segs[:, 1])
    cum = np.concatenate([[0.0], np.cumsum(lens)])
    total = float(cum[-1])
    if total < ds * 6:
        return pts.astype(np.float64)
    n_new = max(12, int(round(total / ds)))
    t_new = np.linspace(0.0, total, n_new, endpoint=False)
    x_new = np.interp(t_new, cum, closed[:, 0])
    y_new = np.interp(t_new, cum, closed[:, 1])
    return np.column_stack([x_new, y_new]).astype(np.float64)


def detect_sharp_corners(
    pts: np.ndarray,
    window: int = 12,
    angle_deg: float = 36.0,
    nms_radius: int = 14,
) -> List[int]:
    """Detect intentional sharp corners (V-cusps, tapered tips, X-junctions)
    along a uniformly resampled closed curve using multi-step chord turning angle."""
    n = len(pts)
    if n < window * 3:
        return []
    win = min(window, n // 6)
    angles = np.zeros(n, dtype=np.float64)
    for i in range(n):
        p_prev = pts[(i - win) % n]
        p_cur = pts[i]
        p_next = pts[(i + win) % n]
        v1 = p_cur - p_prev
        v2 = p_next - p_cur
        n1 = float(np.hypot(v1[0], v1[1]))
        n2 = float(np.hypot(v2[0], v2[1]))
        if n1 < 1e-6 or n2 < 1e-6:
            continue
        cos_a = float(np.clip(np.dot(v1, v2) / (n1 * n2), -1.0, 1.0))
        angles[i] = math.degrees(math.acos(cos_a))

    # Non-maximum suppression circularly
    cand = []
    for i in range(n):
        if angles[i] < angle_deg:
            continue
        is_max = True
        for d in range(-nms_radius, nms_radius + 1):
            if d == 0:
                continue
            j = (i + d) % n
            if angles[j] > angles[i] or (angles[j] == angles[i] and j < i):
                is_max = False
                break
        if is_max:
            cand.append(i)
    return sorted(cand)


def fit_open_spline(seg: np.ndarray, smooth_per_pt: float, out_scale: float = 1.0) -> np.ndarray:
    """Fit a smooth cubic B-spline through an open curve segment while pinning endpoints."""
    m = len(seg)
    if m < 6:
        return seg * out_scale
    k = 3 if m >= 6 else max(1, m - 1)
    # Pin endpoints strongly so corners stay razor-sharp!
    w = np.ones(m, dtype=np.float64)
    w[0] = 6.0
    w[-1] = 6.0
    try:
        tck, u = splprep([seg[:, 0], seg[:, 1]], w=w, k=k, s=float(m) * smooth_per_pt)
        n_eval = max(24, int(m * 3.0))
        u_eval = np.linspace(0.0, 1.0, n_eval)
        xs, ys = splev(u_eval, tck)
        out = np.column_stack([xs, ys])
        out[0] = seg[0]
        out[-1] = seg[-1]
        return out * out_scale
    except Exception:
        return seg * out_scale


def smooth_closed_contour_4x(
    pts_1800: np.ndarray,
    smooth_per_pt: float = 4.5,
    corner_angle_deg: float = 36.0,
    ds: float = 2.0,
    window: int = 12,
    nms_radius: int = 14,
    pre_blur_iters: int = 0,
) -> np.ndarray:
    """Convert a jagged contour in 1800px coords to a razor-sharp cubic B-spline polygon in 7200px coords."""
    pts = resample_closed_by_arclen(pts_1800, ds=ds)
    if pre_blur_iters > 0 and len(pts) > 20:
        # Mild circular Gaussian-like smoothing on raw jagged staircase before corner detection
        ker = np.array([0.25, 0.5, 0.25], dtype=np.float64)
        for _ in range(pre_blur_iters):
            px = np.pad(pts[:, 0], 1, mode="wrap")
            py = np.pad(pts[:, 1], 1, mode="wrap")
            pts[:, 0] = np.convolve(px, ker, mode="valid")
            pts[:, 1] = np.convolve(py, ker, mode="valid")

    corners = detect_sharp_corners(pts, window=window, angle_deg=corner_angle_deg, nms_radius=nms_radius)
    if len(corners) < 2:
        # Pure periodic closed cubic B-spline
        m = len(pts)
        try:
            closed = np.vstack([pts, pts[0]])
            tck, _ = splprep([closed[:, 0], closed[:, 1]], k=3, s=float(m) * smooth_per_pt, per=True)
            u_eval = np.linspace(0.0, 1.0, max(120, int(m * 3.0)), endpoint=False)
            xs, ys = splev(u_eval, tck)
            return np.round(np.column_stack([xs, ys]) * SS).astype(np.int32)
        except Exception:
            return np.round(pts * SS).astype(np.int32)

    pieces = []
    nc = len(corners)
    for ci in range(nc):
        i0 = corners[ci]
        i1 = corners[(ci + 1) % nc]
        if i1 > i0:
            seg = pts[i0:i1 + 1]
        else:
            seg = np.vstack([pts[i0:], pts[:i1 + 1]])
        ev = fit_open_spline(seg, smooth_per_pt=smooth_per_pt, out_scale=float(SS))
        pieces.append(ev[:-1])  # avoid duplicate corner vertex
    poly = np.vstack(pieces)
    return np.round(poly).astype(np.int32)


def transform_contour_to_1800(cnt: np.ndarray, ox0: int, oy0: int, scale: float, dst_x: int, dst_y: int) -> np.ndarray:
    pts = cnt.reshape(-1, 2).astype(np.float64)
    pts[:, 0] = (pts[:, 0] - ox0) * scale + dst_x
    pts[:, 1] = (pts[:, 1] - oy0) * scale + dst_y
    return pts


def build_vector_smooth_masks(
    raw_plaque_2048: np.ndarray,
    raw_heart_2048: np.ndarray,
    raw_ribbon_2048: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, Tuple[int, int, int, int]]:
    """Return vector-smooth (plaque_1800_L, heart_1800_L, ribbon_1800_L, heart_bbox_1800)
    rasterized at 7200x7200 and Lanczos-downsampled to 1800x1800."""
    pys, pxs = np.where(raw_plaque_2048 > 0)
    ox0, oy0, ox1, oy1 = int(pxs.min()), int(pys.min()), int(pxs.max()), int(pys.max())
    raw_w = ox1 - ox0
    raw_h = oy1 - oy0
    scale = TARGET_PLAQUE_W / float(raw_w)
    new_w = int(round(raw_w * scale))
    new_h = int(round(raw_h * scale))
    dst_x = (OUT_SIZE - new_w) // 2
    dst_y = (OUT_SIZE - new_h) // 2
    print(f"  Uniform 1800x1800 transform: scale={scale:.4f}, size={new_w}x{new_h}, pos=({dst_x},{dst_y})")

    hi = OUT_SIZE * SS  # 7200x7200

    # 1. Outer Plaque Silhouette (silky smooth spline removes all sawtooths & ear inflection bumps)
    cnts_p, _ = cv2.findContours(raw_plaque_2048, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cnt_p = max(cnts_p, key=cv2.contourArea)
    pts_p = transform_contour_to_1800(cnt_p, ox0, oy0, scale, dst_x, dst_y)
    poly_p = smooth_closed_contour_4x(
        pts_p, smooth_per_pt=11.0, corner_angle_deg=44.0, ds=2.2, window=15, nms_radius=20, pre_blur_iters=6
    )
    plaque_hi = np.zeros((hi, hi), dtype=np.uint8)
    cv2.fillPoly(plaque_hi, [poly_p], 255, lineType=cv2.LINE_AA)

    # 2. Inner Heart Photo Cutout (ultra-silky arches, zero bokeh bites, sharp top V-cusp & bottom V-tip!)
    cnts_h, _ = cv2.findContours(raw_heart_2048, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cnt_h = max(cnts_h, key=cv2.contourArea)
    pts_h = transform_contour_to_1800(cnt_h, ox0, oy0, scale, dst_x, dst_y)
    poly_h = smooth_closed_contour_4x(
        pts_h, smooth_per_pt=11.0, corner_angle_deg=42.0, ds=2.2, window=15, nms_radius=22, pre_blur_iters=6
    )
    heart_hi = np.zeros((hi, hi), dtype=np.uint8)
    cv2.fillPoly(heart_hi, [poly_h], 255, lineType=cv2.LINE_AA)

    # 3. Calligraphic Tapered Ribbon (RETR_TREE preserves both outer edge & infinity/heart holes!)
    cnts_r, hier_r = cv2.findContours(raw_ribbon_2048, cv2.RETR_TREE, cv2.CHAIN_APPROX_NONE)
    ribbon_hi = np.zeros((hi, hi), dtype=np.uint8)
    if hier_r is not None:
        hier = hier_r[0]
        # Compute nesting depth per contour (even = filled outer, odd = hole)
        def contour_depth(idx: int) -> int:
            d = 0
            p = hier[idx][3]
            while p != -1:
                d += 1
                p = hier[p][3]
            return d

        # Draw in depth order so holes cleanly punch inside outers
        order = sorted(range(len(cnts_r)), key=contour_depth)
        for idx in order:
            area = cv2.contourArea(cnts_r[idx])
            if area < 220:
                continue
            d = contour_depth(idx)
            pts_r = transform_contour_to_1800(cnts_r[idx], ox0, oy0, scale, dst_x, dst_y)
            poly_r = smooth_closed_contour_4x(
                pts_r, smooth_per_pt=3.4, corner_angle_deg=32.0, ds=1.8, window=11, nms_radius=13, pre_blur_iters=3
            )
            fill_val = 255 if (d % 2 == 0) else 0
            cv2.fillPoly(ribbon_hi, [poly_r], fill_val, lineType=cv2.LINE_AA)

    # Clamp ribbon cleanly outside heart cutout (+2 px @ 1800 = 8 px @ 7200) and inside plaque (-16 px @ 1800)
    heart_exp = cv2.dilate(heart_hi, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    plaque_in = cv2.erode(plaque_hi, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (125, 125)))
    ribbon_hi[heart_exp > 127] = 0
    ribbon_hi[plaque_in < 128] = 0

    # Downsample 7200x7200 -> 1800x1800 with Lanczos for ultra-crisp vector anti-aliasing!
    plaque_1800 = np.asarray(Image.fromarray(plaque_hi, "L").resize((OUT_SIZE, OUT_SIZE), Image.LANCZOS), dtype=np.uint8)
    heart_1800 = np.asarray(Image.fromarray(heart_hi, "L").resize((OUT_SIZE, OUT_SIZE), Image.LANCZOS), dtype=np.uint8)
    ribbon_1800 = np.asarray(Image.fromarray(ribbon_hi, "L").resize((OUT_SIZE, OUT_SIZE), Image.LANCZOS), dtype=np.uint8)

    hys, hxs = np.where(heart_1800 > 128)
    hbox = (int(hxs.min()), int(hys.min()), int(hxs.max()), int(hys.max()))
    return plaque_1800, heart_1800, ribbon_1800, hbox


# ---------------------------------------------------------------------------
# 3. Native 300 DPI Photorealistic Hardwood Grain Engine (3600 -> 1800)
# ---------------------------------------------------------------------------

def smooth_fbm_2d(h: int, w: int, grid_h: int, grid_w: int, seed: int) -> np.ndarray:
    """Fast smooth bicubic value noise in [-1, 1] for organic cathedral wood growth rings."""
    rng = np.random.default_rng(seed)
    low = rng.uniform(-1.0, 1.0, size=(grid_h, grid_w)).astype(np.float32)
    return cv2.resize(low, (w, h), interpolation=cv2.INTER_CUBIC)


def generate_crisp_wood_texture(
    base_hex: str,
    dark_hex: str,
    light_hex: str,
    seed: int = 101,
    fine_inlay: bool = False,
) -> np.ndarray:
    """Generate native 300 DPI crisp photorealistic hardwood grain (1800x1800 RGB).
    Synthesized at 3600x3600 -> Lanczos 1800x1800 for ultra-sharp fibers & wood pores."""
    S = TEX_SIZE  # 3600x3600
    rng = np.random.default_rng(seed)

    # Organic cathedral growth-ring domain warping (horizontal plank grain!)
    warp_lo = smooth_fbm_2d(S, S, 10, 6, seed + 1)
    warp_md = smooth_fbm_2d(S, S, 26, 12, seed + 2)
    warp_hi = smooth_fbm_2d(S, S, 64, 24, seed + 3)

    # Build warped Y coordinate field efficiently row-by-row chunks
    ring_freq = 0.042 if fine_inlay else 0.026
    yy = np.linspace(0.0, float(S - 1), S, dtype=np.float32)[:, None]
    warp = (
        warp_lo * (42.0 if fine_inlay else 86.0)
        + warp_md * (16.0 if fine_inlay else 32.0)
        + warp_hi * (5.0 if fine_inlay else 10.0)
    )
    phase = (yy + warp) * ring_freq

    # Asymmetric sawtooth-like growth rings (sharp dark latewood, broader light earlywood)
    s1 = np.sin(phase)
    s2 = np.sin(phase * 2.0 + 0.8) * 0.35
    s3 = np.sin(phase * 3.0 + 1.9) * 0.16
    rings = (s1 + s2 + s3) / 1.45  # approx [-1, 1]
    # Sharpen dark ring valleys like real rotary-cut walnut/oak/birch veneer
    rings_sharp = np.sign(rings) * (np.abs(rings) ** 0.72)

    # Crisp longitudinal wood-fiber striations (1-3 px sharp high-frequency streaks)
    raw_fib = rng.normal(0.0, 1.0, size=(S // 2, S // 8)).astype(np.float32)
    fib_1 = cv2.resize(raw_fib, (S, S), interpolation=cv2.INTER_LINEAR)
    fib_1 = cv2.GaussianBlur(fib_1, (21, 1), 6.0)

    raw_fib2 = rng.normal(0.0, 1.0, size=(S, S // 16)).astype(np.float32)
    fib_2 = cv2.resize(raw_fib2, (S, S), interpolation=cv2.INTER_LINEAR)
    fib_2 = cv2.GaussianBlur(fib_2, (11, 1), 3.0)

    # Open hardwood pores (tiny horizontal dark vessels characteristic of walnut & oak!)
    pore_noise = rng.random((S, S // 6), dtype=np.float32)
    pore_mask = (pore_noise > (0.986 if fine_inlay else 0.976)).astype(np.float32)
    pores = cv2.resize(pore_mask, (S, S), interpolation=cv2.INTER_LINEAR)
    pores = cv2.GaussianBlur(pores, (15, 3), 2.5)
    pores = np.clip(pores * (1.2 if fine_inlay else 2.2), 0.0, 1.0)

    # Combine macro tone variation + cathedral rings + crisp fibers + dark open pores
    broad_tone = smooth_fbm_2d(S, S, 5, 4, seed + 17)
    t_val = (
        0.50
        + rings_sharp * (0.21 if fine_inlay else 0.28)
        + fib_1 * (0.10 if fine_inlay else 0.14)
        + fib_2 * (0.06 if fine_inlay else 0.08)
        + broad_tone * 0.08
        - pores * (0.16 if fine_inlay else 0.26)
    )
    t_val = np.clip(t_val, 0.0, 1.0)

    # Subtle realistic warm studio lighting vignette (slightly brighter upper-left like natural light)
    yv = np.linspace(-1.0, 1.0, S, dtype=np.float32)[:, None]
    xv = np.linspace(-1.0, 1.0, S, dtype=np.float32)[None, :]
    light = 1.0 + (-0.08 * xv - 0.07 * yv) - 0.05 * (xv * xv + yv * yv)
    t_val = np.clip(t_val * light, 0.0, 1.0)

    # Piecewise smooth RGB ramp: dark_hex (0.0) -> base_hex (0.5) -> light_hex (1.0)
    c_dark = np.array(hex_to_rgb(dark_hex), dtype=np.float32)
    c_base = np.array(hex_to_rgb(base_hex), dtype=np.float32)
    c_light = np.array(hex_to_rgb(light_hex), dtype=np.float32)

    low_w = np.clip(t_val * 2.0, 0.0, 1.0)[:, :, None]
    hi_w = np.clip((t_val - 0.5) * 2.0, 0.0, 1.0)[:, :, None]
    rgb_lo = c_dark * (1.0 - low_w) + c_base * low_w
    rgb_hi = c_base * (1.0 - hi_w) + c_light * hi_w
    rgb_3600 = np.where(t_val[:, :, None] < 0.5, rgb_lo, rgb_hi)
    rgb_3600 = np.clip(rgb_3600, 0, 255).astype(np.uint8)

    # Downsample 3600x3600 -> 1800x1800 Lanczos for razor-sharp 300 DPI micro-detail
    im_1800 = Image.fromarray(rgb_3600, "RGB").resize((OUT_SIZE, OUT_SIZE), Image.LANCZOS)
    return np.asarray(im_1800, dtype=np.uint8)


# ---------------------------------------------------------------------------
# 4. Accents & Inner Recess Shadow
# ---------------------------------------------------------------------------

def draw_heart_path(cx: float, cy: float, s: float, n: int = 96) -> List[Tuple[float, float]]:
    pts = []
    for i in range(n):
        t = (i / float(n)) * 2.0 * math.pi
        hx = 16.0 * (math.sin(t) ** 3)
        hy = -(13.0 * math.cos(t) - 5.0 * math.cos(2 * t) - 2.0 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + hx * s, cy + hy * s))
    return pts


def build_heart_accents_1800(rgb_color: Tuple[int, int, int]) -> Image.Image:
    """4x supersampled crisp toggleable decorative tiny hearts strictly inside infinity loops."""
    sc = 4
    hi = OUT_SIZE * sc
    layer = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
    dr = ImageDraw.Draw(layer)
    hearts = [
        # Left loop around "Drive Safe" (centered x≈528, y≈1244..1430)
        (356, 1368, 1.32, False),
        (696, 1368, 1.15, True),
        (764, 1326, 1.40, True),
        # Right loop around "I Love You" (centered x≈1278, y≈1252..1422)
        (1038, 1334, 1.36, True),
        (1118, 1386, 1.10, True),
        (1322, 1218, 1.18, False),
        (1466, 1272, 1.24, True),
        (1426, 1388, 1.24, False),
    ]
    col = (*rgb_color, 255)
    for cx, cy, s, filled in hearts:
        pts = draw_heart_path(cx * sc, cy * sc, s * sc)
        if filled:
            dr.polygon(pts, fill=col)
        else:
            dr.line(pts + [pts[0]], fill=col, width=int(round(6.5 * sc)), joint="curve")
    return layer.resize((OUT_SIZE, OUT_SIZE), Image.LANCZOS)


def build_inner_recess_shadow(heart_mask_1800: np.ndarray) -> Image.Image:
    """Smooth top-left realistic wood-thickness shadow clipped inside heart photo window."""
    M = np.float32([[1, 0, 12], [0, 1, 18]])
    shifted = cv2.warpAffine(heart_mask_1800, M, (OUT_SIZE, OUT_SIZE), borderValue=0)
    edge_band = ((heart_mask_1800 > 128) & (shifted < 128)).astype(np.float32)
    soft = cv2.GaussianBlur(edge_band, (0, 0), 15.0)
    er = cv2.erode(heart_mask_1800, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
    ao = ((heart_mask_1800 > 128) & (er < 128)).astype(np.float32)
    ao_soft = cv2.GaussianBlur(ao, (0, 0), 9.0)
    alpha = np.clip((soft * 0.52 + ao_soft * 0.28) * (heart_mask_1800.astype(np.float32) / 255.0), 0.0, 0.62)
    rgba = np.zeros((OUT_SIZE, OUT_SIZE, 4), dtype=np.uint8)
    rgba[:, :, 0] = 28
    rgba[:, :, 1] = 16
    rgba[:, :, 2] = 8
    rgba[:, :, 3] = (alpha * 255.0).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    SAMPLES.mkdir(parents=True, exist_ok=True)
    ensure_vendor_guides()

    # Clean stale raster-extracted wood_frame_*.png files if present
    for old_f in ASSETS.glob("wood_frame_*.png"):
        old_f.unlink()

    if not CONCEPT_V3.exists():
        raise FileNotFoundError(f"Missing approved concept: {CONCEPT_V3}")

    print("1) Loading concept_v3_walnut_3d_relief.png (bicubic 2048x2048 for clean contour tracing)...")
    src_im = Image.open(CONCEPT_V3).convert("RGB").resize((2048, 2048), Image.BICUBIC)
    rgb = np.asarray(src_im).copy()

    print("2) Extracting raw binary shapes...")
    raw_plaque, raw_heart, raw_ribbon = extract_raw_shapes_2048(rgb)

    # Save crisp demo couple photo crop (gentle UnsharpMask so it prints sharp)
    hy, hx = np.where(raw_heart > 0)
    px0, py0, px1, py1 = max(0, hx.min() - 16), max(0, hy.min() - 16), min(2048, hx.max() + 16), min(2048, hy.max() + 16)
    couple_im = Image.fromarray(rgb[py0:py1, px0:px1].copy()).filter(
        ImageFilter.UnsharpMask(radius=1.4, percent=95, threshold=3)
    )
    couple_im.save(SAMPLES / "couple_hero.png", "PNG")
    print(f"  Saved sharpened sample_photos/couple_hero.png ({couple_im.width}x{couple_im.height})")

    print("3) Fitting corner-preserving cubic B-splines at 4x supersampling (7200x7200 -> 1800x1800)...")
    plaque_1800, heart_1800, ribbon_1800, hbox = build_vector_smooth_masks(raw_plaque, raw_heart, raw_ribbon)
    print(f"  HEART_PHOTO_BOX (1800px): x0={hbox[0]}, y0={hbox[1]}, x1={hbox[2]}, y1={hbox[3]}")

    # Heart photo mask expanded +3 px under inner wood rim so zero seam ever appears
    heart_photo_mask_1800 = cv2.dilate(heart_1800, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    heart_photo_mask_1800 = np.clip(
        cv2.GaussianBlur(heart_photo_mask_1800.astype(np.float32), (0, 0), 0.5), 0, 255
    ).astype(np.uint8)

    # Base plaque alpha = vector-smooth outer silhouette MINUS vector-smooth inner heart cutout
    base_alpha = np.clip(
        (plaque_1800.astype(np.float32) * (1.0 - heart_1800.astype(np.float32) / 255.0)),
        0, 255,
    ).astype(np.uint8)

    # Save die-cut mask, heart photo mask, and inner recess shadow
    diecut_rgba = np.zeros((OUT_SIZE, OUT_SIZE, 4), dtype=np.uint8)
    diecut_rgba[:, :, :3] = 255
    diecut_rgba[:, :, 3] = plaque_1800
    Image.fromarray(diecut_rgba, "RGBA").save(ASSETS / "plaque_diecut_mask.png", "PNG")

    hmask_rgba = np.zeros((OUT_SIZE, OUT_SIZE, 4), dtype=np.uint8)
    hmask_rgba[:, :, :3] = 255
    hmask_rgba[:, :, 3] = heart_photo_mask_1800
    Image.fromarray(hmask_rgba, "RGBA").save(ASSETS / "heart_photo_mask.png", "PNG")

    build_inner_recess_shadow(heart_photo_mask_1800).save(ASSETS / "heart_inner_recess_shadow.png", "PNG")

    print("4) Synthesizing native 300 DPI photorealistic hardwood grain for 6 separate modular colorways...")
    for idx, (slug, label, b_base, b_dark, b_light, r_base, r_dark, r_light, text_hex, is_recessed) in enumerate(COLORWAYS):
        body_rgb = generate_crisp_wood_texture(b_base, b_dark, b_light, seed=101 + idx * 13, fine_inlay=False)
        rib_rgb = generate_crisp_wood_texture(r_base, r_dark, r_light, seed=401 + idx * 17, fine_inlay=True)

        base_rgba = np.dstack([body_rgb, base_alpha])
        rib_rgba = np.dstack([rib_rgb, ribbon_1800])

        Image.fromarray(base_rgba, "RGBA").save(ASSETS / f"wood_base_{slug}.png", "PNG")
        Image.fromarray(rib_rgba, "RGBA").save(ASSETS / f"wood_ribbon_{slug}.png", "PNG")
        build_heart_accents_1800(hex_to_rgb(text_hex)).save(ASSETS / f"heart_accents_{slug}.png", "PNG")
        print(f"  Saved wood_base_{slug}.png + wood_ribbon_{slug}.png + heart_accents_{slug}.png ({label})")

    print("ALL_VECTOR_SMOOTH_ASSETS_READY")


if __name__ == "__main__":
    main()
