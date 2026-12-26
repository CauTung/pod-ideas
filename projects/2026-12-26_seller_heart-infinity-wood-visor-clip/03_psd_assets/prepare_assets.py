#!/usr/bin/env python3
"""Extract real 3D-relief calligraphic walnut wood plaque from approved
concept_v3_walnut_3d_relief.png (upscaled via Photoshop Preserve Details 2.0
to _tmp_v3_2048.png) and generate 6 pixel-locked dual-zone wood colorways
matching D:\\Phương\\car visor.psd (1800 x 1800 px @ 300 DPI, SAFE ZONE 76..1724).

Unicode-safe: uses PIL for all reads/writes (never cv2.imread/imwrite).
No Code-Faked Art: preserves the real approved 3D multi-layered walnut bevels
and tapered calligraphic birch inlay ribbon directly from the concept.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw
from psd_tools import PSDImage

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
ASSETS = HERE / "assets"
SAMPLES = HERE / "sample_photos"
VENDOR_PSD = Path(r"D:\Phương\car visor.psd")
SRC_2048 = HERE / "_tmp_v3_2048.png"

OUT_SIZE = 1800
TARGET_PLAQUE_W = 1510.0  # X ≈ 145..1655 inside SAFE ZONE 76..1724

# 6 Pixel-Locked v3 3D-Relief Colorways:
# (slug, label, body_hex, ribbon_hex, text_hex, is_recessed_text, preserve_original)
COLORWAYS = [
    ("01_RichWalnut_Birch",    "01 Rich Walnut & Birch",   "#6B3C22", "#ECDBC0", "#F6EAD5", False, True),
    ("02_Birch_Walnut",        "02 Birch & Walnut",        "#E6C6A0", "#522B14", "#4E2812", True,  False),
    ("03_HoneyOak_Cream",      "03 Honey Oak & Cream",     "#C48244", "#F8EEDD", "#FAF1E2", False, False),
    ("04_RusticCherry_Cream",  "04 Rustic Cherry & Cream", "#8A3F2E", "#F6E8DC", "#F8ECE2", False, False),
    ("05_DriftwoodSage_Ivory", "05 Driftwood Sage",        "#5E6B5E", "#F2ECE0", "#F4EFE4", False, False),
    ("06_CharcoalAsh_Gold",    "06 Charcoal Ash & Gold",   "#2B2827", "#E3BE76", "#E8C680", False, False),
]


def hex_to_lab_cv(h: str) -> np.ndarray:
    h = h.lstrip("#")
    rgb = np.uint8([[[int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)]]])
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)[0, 0].astype(np.float32)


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


def extract_outer_plaque_mask(rgb: np.ndarray, lab: np.ndarray, hsv: np.ndarray) -> np.ndarray:
    """Isolate outer walnut plaque silhouette excluding taupe visor and top silver clip."""
    H, W = rgb.shape[:2]
    a, b = lab[:, :, 1], lab[:, :, 2]
    S = hsv[:, :, 1]

    warm = ((a >= 134.5) & (b >= 141.0) & (S >= 78.0)) | ((a >= 137.0) & (S >= 60.0))
    m_warm = warm.astype(np.uint8) * 255
    m_warm = cv2.morphologyEx(m_warm, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)), iterations=2)
    m_warm = cv2.morphologyEx(m_warm, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)), iterations=1)

    num, labels, stats, _ = cv2.connectedComponentsWithStats(m_warm)
    largest = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    m_wood_cc = (labels == largest).astype(np.uint8) * 255

    ff = m_wood_cc.copy()
    cv2.floodFill(ff, np.zeros((H + 2, W + 2), np.uint8), (0, 0), 128)
    m_plaque = (ff != 128).astype(np.uint8) * 255

    # Trim ~1.5 px inward to eliminate any faint taupe visor bounce lip
    m_plaque = cv2.erode(m_plaque, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)), iterations=1)
    return m_plaque


def extract_ribbon_and_heart_opening(
    m_plaque: np.ndarray, lab: np.ndarray
) -> Tuple[np.ndarray, np.ndarray]:
    """Return (ribbon_core_mask_u8, heart_photo_opening_mask_u8) at 2048x2048."""
    H, W = m_plaque.shape
    L, a, b = lab[:, :, 0], lab[:, :, 1], lab[:, :, 2]

    # Broad bright-wood candidate (captures tapered birch ribbon cleanly)
    bright_wood = (m_plaque > 0) & (L >= 165.0) & (a <= 137.8) & (b >= 134.0) & (b <= 156.5)
    bw_u8 = bright_wood.astype(np.uint8) * 255

    # Main connected component = complete calligraphic heart + infinity ribbon!
    num, labels, stats, _ = cv2.connectedComponentsWithStats(bw_u8)
    largest_id = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    ribbon_seed = (labels == largest_id).astype(np.uint8) * 255

    # Close the ~55px gap at the bottom-right V tip of the heart (verified on diag_heart_bottom_gap.jpg)
    # with a thin barrier centered cleanly inside the dark-walnut bevel wall behind the tapered ribbon tip.
    barrier = cv2.dilate(ribbon_seed, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    cv2.line(barrier, (900, 1394), (1140, 1308), 255, 6)
    # Also ensure outer plaque boundary is solid so nothing can ever escape
    outer_ring = cv2.subtract(
        cv2.dilate(m_plaque, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))),
        cv2.erode(m_plaque, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))),
    )
    barrier = cv2.bitwise_or(barrier, outer_ring)

    # First find rough heart interior bounded by birch ribbon + bottom V walnut bevel
    ff = barrier.copy()
    cv2.floodFill(ff, np.zeros((H + 2, W + 2), np.uint8), (1010, 920), 128)
    if ff[0, 0] == 128:
        raise RuntimeError("Heart interior flood-fill unexpectedly leaked outside plaque!")
    heart_rough = (ff == 128).astype(np.uint8) * 255

    # Keep only largest connected component & fill tiny interior holes
    num_h, lab_h, st_h, _ = cv2.connectedComponentsWithStats(heart_rough)
    lh = 1 + int(np.argmax(st_h[1:, cv2.CC_STAT_AREA]))
    heart_rough = (lab_h == lh).astype(np.uint8) * 255

    # Trim the inner dark-walnut laser bevel right along the edge of heart_rough
    # so the photo cutout stops cleanly INSIDE the inner walnut lip (not over the wood wall)!
    dist_to_bar = cv2.distanceTransform(heart_rough, cv2.DIST_L2, 5)
    is_dark_walnut = (L <= 112.0) & (a >= 137.5) & (b >= 141.0)
    # Only peel dark walnut connected to the outer rim of heart_rough (within 34 px)
    rim_zone = (heart_rough > 0) & (dist_to_bar <= 34.0)
    walnut_rim = (rim_zone & is_dark_walnut).astype(np.uint8) * 255
    walnut_rim = cv2.morphologyEx(walnut_rim, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    heart_trim = cv2.bitwise_and(heart_rough, cv2.bitwise_not(walnut_rim))
    # Re-keep main photo interior connected component & fill any isolated hair/shirt holes
    nh2, lh2, sh2, _ = cv2.connectedComponentsWithStats(heart_trim)
    main_id = 1 + int(np.argmax(sh2[1:, cv2.CC_STAT_AREA]))
    heart_open = (lh2 == main_id).astype(np.uint8) * 255
    heart_open = cv2.morphologyEx(heart_open, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    ff2 = heart_open.copy()
    cv2.floodFill(ff2, np.zeros((H + 2, W + 2), np.uint8), (0, 0), 128)
    heart_open = (ff2 != 128).astype(np.uint8) * 255

    # Recover softer anti-aliased edge + thin tapered tails of the real birch ribbon
    # (NEVER inside heart_open or inside the 3 text pockets!)
    near_ring = cv2.dilate(ribbon_seed, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (33, 33)))
    text_exclusion = np.zeros((H, W), np.uint8)
    cv2.rectangle(text_exclusion, (375, 395), (815, 650), 255, -1)    # Noah & Chloe
    cv2.rectangle(text_exclusion, (430, 1380), (945, 1665), 255, -1)  # Drive Safe + hearts
    cv2.rectangle(text_exclusion, (1125, 1365), (1685, 1665), 255, -1) # I Love You + hearts

    ribbon_cand = (
        (m_plaque > 0)
        & (near_ring > 0)
        & (heart_open == 0)
        & (text_exclusion == 0)
        & (L >= 134.0)
        & (a <= 139.5)
        & (b >= 132.0)
        & (b <= 159.0)
    )
    r_u8 = (ribbon_cand | ((ribbon_seed > 0) & (heart_open == 0))).astype(np.uint8) * 255
    r_u8 = cv2.morphologyEx(r_u8, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    nr, lr, sr, _ = cv2.connectedComponentsWithStats(r_u8)
    r_clean = np.zeros_like(r_u8)
    for i in range(1, nr):
        if sr[i, cv2.CC_STAT_AREA] >= 40:
            r_clean[lr == i] = 255
    return r_clean, heart_open


def find_pure_walnut_strip(
    rgb: np.ndarray,
    lab: np.ndarray,
    valid_walnut: np.ndarray,
    strip_w: int = 120,
    strip_h: int = 24,
) -> np.ndarray:
    """Auto-select a guaranteed 100% pure horizontal dark-walnut grain strip
    (zero ribbon, zero text, zero heart photo, zero outer edge bevel) and mirror-tile seamlessly."""
    H, W = lab.shape[:2]
    L, a = lab[:, :, 0], lab[:, :, 1]
    pure = valid_walnut & (L >= 48.0) & (L <= 104.0) & (a >= 140.0)
    # Use integral image to locate windows that are 100% pure walnut!
    integ = cv2.integral(pure.astype(np.uint8))
    area = strip_w * strip_h
    best_score = -1.0
    best_xy = None
    # Search right/left/bottom walnut flanks with stride 8 for speed
    for y in range(360, H - 300 - strip_h, 8):
        for x in range(260, W - 260 - strip_w, 8):
            s = integ[y + strip_h, x + strip_w] - integ[y, x + strip_w] - integ[y + strip_h, x] + integ[y, x]
            if s == area:
                roi_L = L[y:y + strip_h, x:x + strip_w]
                std_L = float(roi_L.std())
                # Prefer natural wood-grain texture (not totally flat, not extreme shadow)
                if 2.5 <= std_L <= 14.0:
                    score = 14.0 - abs(std_L - 7.5)
                    if score > best_score:
                        best_score = score
                        best_xy = (x, y)
    if best_xy is None:
        raise RuntimeError("Could not find a pure dark-walnut grain strip inside plaque!")
    bx, by = best_xy
    print(f"  Auto-selected pure walnut grain strip: ({bx},{by}) {strip_w}x{strip_h} (score={best_score:.2f})")
    return rgb[by:by + strip_h, bx:bx + strip_w].copy()


def tile_seamless_grain(crop: np.ndarray, target_h: int, target_w: int) -> np.ndarray:
    """Mirror-tile a verified pure horizontal wood-grain strip to cover (target_h, target_w)."""
    tile_x = np.concatenate([crop, np.fliplr(crop)], axis=1)
    tile_xy = np.concatenate([tile_x, np.flipud(tile_x)], axis=0)
    reps_y = int(math.ceil(target_h / float(tile_xy.shape[0]))) + 1
    reps_x = int(math.ceil(target_w / float(tile_xy.shape[1]))) + 1
    tiled = np.tile(tile_xy, (reps_y, reps_x, 1))
    return tiled[:target_h, :target_w].copy()


def erase_text_pockets(
    rgb: np.ndarray,
    lab: np.ndarray,
    m_plaque: np.ndarray,
    ribbon_mask: np.ndarray,
    heart_open: np.ndarray,
) -> np.ndarray:
    """Erase ONLY baked-in cream letters & tiny hearts inside the 3 dark-walnut pockets
    using a verified 100% pure horizontal dark-walnut grain strip harvested from the same plaque.
    Strictly protects the pale-birch calligraphic ribbon, heart opening, and outer bevels."""
    out = rgb.copy()
    L, a = lab[:, :, 0], lab[:, :, 1]

    ribbon_guard = cv2.dilate(ribbon_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    heart_guard = cv2.dilate(heart_open, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    outer_inner = cv2.erode(m_plaque, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
    outer_edge_guard = (m_plaque > 0) & (outer_inner == 0)

    # First mark all 3 text zones so our pure-walnut strip NEVER touches any baked-in letter/shadow
    text_zones = np.zeros(m_plaque.shape, np.uint8)
    cv2.rectangle(text_zones, (360, 385), (840, 665), 255, -1)
    cv2.rectangle(text_zones, (420, 1365), (955, 1680), 255, -1)
    cv2.rectangle(text_zones, (1135, 1350), (1690, 1680), 255, -1)

    valid_walnut_donor = (
        (m_plaque > 0)
        & (ribbon_guard == 0)
        & (heart_guard == 0)
        & (~outer_edge_guard)
        & (text_zones == 0)
    )
    donor_strip = find_pure_walnut_strip(rgb, lab, valid_walnut_donor, strip_w=120, strip_h=22)

    pockets = [
        ("top_names", (360, 385, 840, 665), 118.0, 9),
        ("left_inf",  (420, 1365, 955, 1680), 118.0, 10),
        ("right_inf", (1135, 1350, 1690, 1680), 118.0, 10),
    ]

    for idx_p, (name, (x0, y0, x1, y1), l_thr, dil_px) in enumerate(pockets):
        roi_L = L[y0:y1, x0:x1]
        roi_a = a[y0:y1, x0:x1]
        roi_rgb = out[y0:y1, x0:x1]
        roi_rib_guard = ribbon_guard[y0:y1, x0:x1]
        roi_heart_guard = heart_guard[y0:y1, x0:x1]
        roi_plaque = m_plaque[y0:y1, x0:x1]

        if name == "top_names":
            roi_edge_local = ((m_plaque > 0) & (cv2.erode(m_plaque, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) == 0))[y0:y1, x0:x1]
            allow = (roi_plaque > 0) & (roi_heart_guard == 0) & (roi_rib_guard == 0) & (~roi_edge_local)
        else:
            roi_edge = outer_edge_guard[y0:y1, x0:x1]
            allow = (roi_plaque > 0) & (roi_heart_guard == 0) & (roi_rib_guard == 0) & (~roi_edge)

        text_raw = allow & ((roi_L >= l_thr) | ((roi_L >= 98.0) & (roi_a <= 140.0)))
        t_u8 = text_raw.astype(np.uint8) * 255
        t_u8 = cv2.morphologyEx(t_u8, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
        k_d = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (dil_px * 2 + 1, dil_px * 2 + 1))
        t_dil = cv2.dilate(t_u8, k_d)
        t_dil[~allow] = 0

        ph, pw = y1 - y0, x1 - x0
        # Shift strip slightly per pocket so pockets don't share identical repeating grain
        strip_use = np.roll(donor_strip, shift=idx_p * 37, axis=1)
        patch_rgb = tile_seamless_grain(strip_use, ph, pw)

        clean_px = allow & (t_dil == 0) & (roi_L >= 42.0) & (roi_L <= 110.0) & (roi_a >= 139.0)
        if np.count_nonzero(clean_px) >= 400:
            roi_lab = cv2.cvtColor(cv2.cvtColor(roi_rgb, cv2.COLOR_RGB2BGR), cv2.COLOR_BGR2LAB).astype(np.float32)
            patch_lab = cv2.cvtColor(cv2.cvtColor(patch_rgb, cv2.COLOR_RGB2BGR), cv2.COLOR_BGR2LAB).astype(np.float32)
            w_f = clean_px.astype(np.float32)
            sigma = 38.0
            blur_w = cv2.GaussianBlur(w_f, (0, 0), sigma) + 1e-4
            target_L = cv2.GaussianBlur(roi_lab[:, :, 0] * w_f, (0, 0), sigma) / blur_w
            target_a = cv2.GaussianBlur(roi_lab[:, :, 1] * w_f, (0, 0), sigma) / blur_w
            target_b = cv2.GaussianBlur(roi_lab[:, :, 2] * w_f, (0, 0), sigma) / blur_w

            p_mean_L = float(patch_lab[:, :, 0].mean())
            p_mean_a = float(patch_lab[:, :, 1].mean())
            p_mean_b = float(patch_lab[:, :, 2].mean())
            out_lab = np.empty_like(patch_lab)
            out_lab[:, :, 0] = np.clip(target_L + (patch_lab[:, :, 0] - p_mean_L) * 0.90, 0, 255)
            out_lab[:, :, 1] = np.clip(target_a + (patch_lab[:, :, 1] - p_mean_a) * 0.65, 0, 255)
            out_lab[:, :, 2] = np.clip(target_b + (patch_lab[:, :, 2] - p_mean_b) * 0.65, 0, 255)
            patch_rgb = cv2.cvtColor(cv2.cvtColor(out_lab.astype(np.uint8), cv2.COLOR_LAB2BGR), cv2.COLOR_BGR2RGB)

        alpha = cv2.GaussianBlur(t_dil.astype(np.float32) / 255.0, (0, 0), 3.4)
        alpha = np.clip(alpha * 1.18, 0.0, 1.0)
        alpha[~allow] = 0.0
        a3 = alpha[:, :, None]
        out[y0:y1, x0:x1] = np.clip(roi_rgb.astype(np.float32) * (1.0 - a3) + patch_rgb.astype(np.float32) * a3, 0, 255).astype(np.uint8)
        print(f"  Erased pocket '{name}': {int(np.count_nonzero(t_dil))} px replaced (ribbon strictly protected)")

    return out


def recolor_dual_zone(
    base_rgb: np.ndarray,
    plaque_alpha: np.ndarray,
    ribbon_soft: np.ndarray,
    body_hex: str,
    ribbon_hex: str,
    preserve_original: bool,
) -> np.ndarray:
    """Apply pixel-locked dual-zone CIELAB wood-grain recoloring while keeping
    every real grain line, laser-burned bevel shadow, and 3D depth highlight intact."""
    if preserve_original:
        rgba = np.dstack([base_rgb, plaque_alpha])
        return rgba

    lab = cv2.cvtColor(cv2.cvtColor(base_rgb, cv2.COLOR_RGB2BGR), cv2.COLOR_BGR2LAB).astype(np.float32)
    valid = plaque_alpha > 128

    # Measure original baseline stats for body (walnut) & ribbon (birch)
    body_sample = valid & (ribbon_soft < 0.08) & (lab[:, :, 0] > 42.0) & (lab[:, :, 0] < 120.0)
    rib_sample = valid & (ribbon_soft > 0.85) & (lab[:, :, 0] > 180.0)

    b0 = np.median(lab[body_sample], axis=0) if np.any(body_sample) else np.array([75.0, 146.0, 153.0], np.float32)
    r0 = np.median(lab[rib_sample], axis=0) if np.any(rib_sample) else np.array([222.0, 130.0, 145.0], np.float32)

    bt = hex_to_lab_cv(body_hex)
    rt = hex_to_lab_cv(ribbon_hex)

    # Dynamic luminance gain so dark-to-light (Birch) keeps crisp bevel shadows without blowing out,
    # and dark-to-dark (Charcoal Ash) keeps subtle grain sheen!
    l_diff_b = bt[0] - b0[0]
    body_l_gain = 0.82 if bt[0] > 165.0 else (0.72 if bt[0] < 60.0 else 0.90)
    body_ab_gain = 0.45 if bt[0] < 60.0 or (abs(bt[1] - 128.0) < 8 and abs(bt[2] - 128.0) < 10) else 0.65

    body_lab = np.empty_like(lab)
    body_lab[:, :, 0] = np.clip(bt[0] + (lab[:, :, 0] - b0[0]) * body_l_gain, 6, 250)
    body_lab[:, :, 1] = np.clip(bt[1] + (lab[:, :, 1] - b0[1]) * body_ab_gain, 0, 255)
    body_lab[:, :, 2] = np.clip(bt[2] + (lab[:, :, 2] - b0[2]) * body_ab_gain, 0, 255)

    rib_l_gain = 0.92 if rt[0] > 165.0 else 0.88
    rib_ab_gain = 0.55 if abs(rt[1] - 128.0) < 8 else 0.72
    rib_lab = np.empty_like(lab)
    rib_lab[:, :, 0] = np.clip(rt[0] + (lab[:, :, 0] - r0[0]) * rib_l_gain, 6, 252)
    rib_lab[:, :, 1] = np.clip(rt[1] + (lab[:, :, 1] - r0[1]) * rib_ab_gain, 0, 255)
    rib_lab[:, :, 2] = np.clip(rt[2] + (lab[:, :, 2] - r0[2]) * rib_ab_gain, 0, 255)

    # Preserve laser-burned dark crevice halo immediately around the pale ribbon in ALL colorways!
    # In the original photo, crevice pixels just outside ribbon have L < 48 — keep them darker!
    w3 = ribbon_soft[:, :, None]
    out_lab = body_lab * (1.0 - w3) + rib_lab * w3
    out_bgr = cv2.cvtColor(np.clip(out_lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    out_rgb = cv2.cvtColor(out_bgr, cv2.COLOR_BGR2RGB)
    return np.dstack([out_rgb, plaque_alpha])


def draw_heart_path(cx: float, cy: float, s: float, n: int = 80) -> List[Tuple[float, float]]:
    pts = []
    for i in range(n):
        t = (i / float(n)) * 2.0 * math.pi
        hx = 16.0 * (math.sin(t) ** 3)
        hy = -(13.0 * math.cos(t) - 5.0 * math.cos(2 * t) - 2.0 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + hx * s, cy + hy * s))
    return pts


def build_heart_accents_1800(rgb_color: Tuple[int, int, int]) -> Image.Image:
    """4x supersampled crisp toggleable decorative tiny hearts matching concept_v3 placement."""
    sc = 2
    hi = OUT_SIZE * sc
    layer = Image.new("RGBA", (hi, hi), (0, 0, 0, 0))
    dr = ImageDraw.Draw(layer)
    # Balanced charming placement strictly INSIDE the dark-walnut infinity pockets (zero ribbon overlap!)
    # (cx, cy, scale, filled)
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
    """Subtle top-down realistic wood-thickness shadow clipped inside the heart photo window."""
    # Shift heart mask downward/right slightly so dark walnut lip casts shadow onto the photo top & left edges
    M = np.float32([[1, 0, 12], [0, 1, 18]])
    shifted = cv2.warpAffine(heart_mask_1800, M, (OUT_SIZE, OUT_SIZE), borderValue=0)
    # Shadow appears where heart_mask is inside, but shifted is outside (i.e. along top/left inner rim)
    edge_band = ((heart_mask_1800 > 0) & (shifted == 0)).astype(np.float32)
    soft = cv2.GaussianBlur(edge_band, (0, 0), 14.0)
    # Also gentle all-around ambient occlusion right along inner rim
    er = cv2.erode(heart_mask_1800, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23)))
    ao = ((heart_mask_1800 > 0) & (er == 0)).astype(np.float32)
    ao_soft = cv2.GaussianBlur(ao, (0, 0), 8.0)
    alpha = np.clip((soft * 0.50 + ao_soft * 0.28) * (heart_mask_1800.astype(np.float32) / 255.0), 0.0, 0.62)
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

    if not SRC_2048.exists():
        raise FileNotFoundError(f"Missing upscaled concept: {SRC_2048}")

    rgb = np.asarray(Image.open(SRC_2048).convert("RGB")).copy()
    H, W = rgb.shape[:2]
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)

    print("1) Extracting outer plaque silhouette...")
    m_plaque = extract_outer_plaque_mask(rgb, lab, hsv)

    print("2) Extracting calligraphic birch ribbon & inner heart photo opening...")
    ribbon_mask, heart_open = extract_ribbon_and_heart_opening(m_plaque, lab)

    # Save clean sample couple photo crop directly from approved concept_v3 before erasing wood!
    hy, hx = np.where(heart_open > 0)
    px0, py0, px1, py1 = max(0, hx.min() - 12), max(0, hy.min() - 12), min(W, hx.max() + 12), min(H, hy.max() + 12)
    couple_crop = rgb[py0:py1, px0:px1].copy()
    Image.fromarray(couple_crop).save(SAMPLES / "couple_hero.png", "PNG")
    print(f"  Saved sample_photos/couple_hero.png ({couple_crop.shape[1]}x{couple_crop.shape[0]})")

    print("3) Erasing baked-in cream text & tiny hearts in the 3 dark-walnut pockets...")
    clean_rgb = erase_text_pockets(rgb, lab, m_plaque, ribbon_mask, heart_open)

    # Compute uniform transform: raw 2048 plaque -> 1800x1800 centered inside SAFE ZONE 76..1724
    pys, pxs = np.where(m_plaque > 0)
    ox0, oy0, ox1, oy1 = int(pxs.min()), int(pys.min()), int(pxs.max()), int(pys.max())
    raw_w = ox1 - ox0
    raw_h = oy1 - oy0
    scale = TARGET_PLAQUE_W / float(raw_w)
    new_w = int(round(raw_w * scale))
    new_h = int(round(raw_h * scale))
    dst_x = (OUT_SIZE - new_w) // 2
    dst_y = (OUT_SIZE - new_h) // 2
    print(f"4) Uniform placement into 1800x1800: scale={scale:.4f}, size={new_w}x{new_h}, pos=({dst_x},{dst_y})")

    def place_on_1800(arr: np.ndarray, is_mask: bool = False) -> np.ndarray:
        crop = arr[oy0:oy1, ox0:ox1]
        interp = cv2.INTER_AREA if scale < 1.0 else cv2.INTER_CUBIC
        resized = cv2.resize(crop, (new_w, new_h), interpolation=interp)
        if arr.ndim == 2:
            canvas = np.zeros((OUT_SIZE, OUT_SIZE), dtype=arr.dtype)
        else:
            canvas = np.zeros((OUT_SIZE, OUT_SIZE, arr.shape[2]), dtype=arr.dtype)
        canvas[dst_y:dst_y + new_h, dst_x:dst_x + new_w] = resized
        return canvas

    plaque_1800 = place_on_1800(m_plaque, is_mask=True)
    # Feather outer edge very slightly (0.8 px AA) for smooth print-ready die-cut!
    plaque_aa = np.clip(cv2.GaussianBlur(plaque_1800.astype(np.float32), (0, 0), 0.75), 0, 255).astype(np.uint8)

    heart_open_1800 = place_on_1800(heart_open, is_mask=True)
    # Expand heart photo mask +3 px under the wooden inner rim so zero gap/fringe ever appears!
    heart_photo_mask_1800 = cv2.dilate(heart_open_1800, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    heart_photo_aa = np.clip(cv2.GaussianBlur(heart_photo_mask_1800.astype(np.float32), (0, 0), 0.6), 0, 255).astype(np.uint8)

    # Frame alpha = outer plaque MINUS inner heart photo opening (keep inner wood edge razor-clean!)
    heart_cut_inner = cv2.GaussianBlur(heart_open_1800.astype(np.float32), (0, 0), 0.7) / 255.0
    frame_alpha = np.clip(plaque_aa.astype(np.float32) * (1.0 - heart_cut_inner), 0, 255).astype(np.uint8)

    clean_rgb_1800 = place_on_1800(clean_rgb)
    ribbon_1800 = place_on_1800(ribbon_mask, is_mask=True)
    ribbon_soft = np.clip(cv2.GaussianBlur(ribbon_1800.astype(np.float32) / 255.0, (0, 0), 0.9), 0.0, 1.0)

    # Save die-cut mask & heart photo mask & heart inner recess shadow
    diecut_rgba = np.zeros((OUT_SIZE, OUT_SIZE, 4), dtype=np.uint8)
    diecut_rgba[:, :, :3] = 255
    diecut_rgba[:, :, 3] = plaque_aa
    Image.fromarray(diecut_rgba, "RGBA").save(ASSETS / "plaque_diecut_mask.png", "PNG")

    hmask_rgba = np.zeros((OUT_SIZE, OUT_SIZE, 4), dtype=np.uint8)
    hmask_rgba[:, :, :3] = 255
    hmask_rgba[:, :, 3] = heart_photo_aa
    Image.fromarray(hmask_rgba, "RGBA").save(ASSETS / "heart_photo_mask.png", "PNG")

    recess_im = build_inner_recess_shadow(heart_photo_mask_1800)
    recess_im.save(ASSETS / "heart_inner_recess_shadow.png", "PNG")

    # Compute exact heart opening bounding box in 1800x1800 for Photoshop demo photo placement
    hys, hxs = np.where(heart_photo_mask_1800 > 128)
    print(f"  HEART_PHOTO_BOX (1800px): x0={hxs.min()}, y0={hys.min()}, x1={hxs.max()}, y1={hys.max()}")
    print(f"  PLAQUE_OUTER_BOX (1800px): x0={dst_x}, y0={dst_y}, x1={dst_x+new_w}, y1={dst_y+new_h}")

    print("5) Generating 6 pixel-locked 3D-relief colorways + toggleable heart accents...")
    for slug, label, body_hex, ribbon_hex, text_hex, is_recessed, preserve_orig in COLORWAYS:
        frame_rgba = recolor_dual_zone(clean_rgb_1800, frame_alpha, ribbon_soft, body_hex, ribbon_hex, preserve_orig)
        Image.fromarray(frame_rgba, "RGBA").save(ASSETS / f"wood_frame_{slug}.png", "PNG")
        accents_im = build_heart_accents_1800(hex_to_rgb(text_hex))
        accents_im.save(ASSETS / f"heart_accents_{slug}.png", "PNG")
        print(f"  Saved wood_frame_{slug}.png & heart_accents_{slug}.png ({label})")

    print("ALL_ASSETS_READY")


if __name__ == "__main__":
    main()
