#!/usr/bin/env python3
"""Photorealistic 1600x1600 PNG mockup compositor for D:\\Con Quạ\\Mẫu 21 (bg1..bg3).

v2 Realism Upgrade:
  - Candid smartphone-flash optics & subtle 3D perspective tilt so cards sit naturally
    on bumpy, rumpled plush fleece/faux fur (zero flat "pasted-on AI" feel).
  - Sculpted 3D wavy fold shading & warm fairy-light bloom on flatter backdrops.
  - Deep 3-layer pile-depression + directional flash cast + tight contact occlusion shadows.
  - Prominent crisp spiky fur tufts / curly sherpa clumps physically overlapping ON TOP
    of BOTH Front & Back cards (with micro-shadows onto the card surface), carefully
    profiled so couple faces, names, and "since 06.21.2019" remain 100% readable.
  - Fine matched camera sensor grain across card + background.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

OUT_SIZE = 1600
FRONT_BOX = (11, 10, 1010, 634)
BACK_BOX = (11, 654, 1010, 1278)

SRC_DIR = Path(r"D:\Con Quạ\Mẫu 21")
OUT_DIR = SRC_DIR / "mockups"
HERE = Path(__file__).resolve().parent
SCENES_DIR = HERE / "scenes"
EXTS = (".png", ".jpg", ".jpeg", ".webp")

SCENE_SPECS = [
    ("01_sage_stars", "scene_01_sage_stars", "01 Sage Stars"),
    ("02_pink_fur", "scene_02_pink_fur", "02 Pink Fur"),
    ("03_sage_wallet", "scene_03_sage_wallet", "03 Sage Wallet"),
    ("04_sage_cozy", "scene_04_sage_cozy", "04 Sage Cozy"),
]


def find_scene(stem: str) -> Optional[Path]:
    for ext in EXTS:
        p = SCENES_DIR / f"{stem}{ext}"
        if p.exists():
            return p
    return None


def crop_cover_square(im: Image.Image, size: int, zoom_frac: float = 1.0, offset_xy: Tuple[float, float] = (0.0, 0.0)) -> Image.Image:
    w, h = im.size
    side = int(round(min(w, h) * zoom_frac))
    cx = w / 2.0 + offset_xy[0] * w
    cy = h / 2.0 + offset_xy[1] * h
    left = max(0, min(w - side, int(round(cx - side / 2.0))))
    top = max(0, min(h - side, int(round(cy - side / 2.0))))
    return im.crop((left, top, left + side, top + side)).resize((size, size), Image.LANCZOS)


def add_fairy_bloom(rgb_arr: np.ndarray, threshold: float = 225.0, strength: float = 0.42) -> np.ndarray:
    """Enhance bright warm micro-LED bulbs with realistic halation bloom."""
    lum = rgb_arr[..., 0] * 0.45 + rgb_arr[..., 1] * 0.40 + rgb_arr[..., 2] * 0.15
    mask = np.clip((lum - threshold) / (255.0 - threshold), 0.0, 1.0)
    # Warm golden tint for glow
    glow_src = np.zeros_like(rgb_arr)
    glow_src[..., 0] = mask * 255.0
    glow_src[..., 1] = mask * 212.0
    glow_src[..., 2] = mask * 128.0
    g_img = Image.fromarray(np.clip(glow_src, 0, 255).astype(np.uint8), mode="RGB")
    g_tight = np.asarray(g_img.filter(ImageFilter.GaussianBlur(10)), dtype=np.float32)
    g_wide = np.asarray(g_img.filter(ImageFilter.GaussianBlur(34)), dtype=np.float32)
    # Screen-like additive warm bloom
    out = rgb_arr + (g_tight * 0.65 + g_wide * 0.55) * strength
    return np.clip(out, 0, 255)


def sculpt_rumpled_sage(im: Image.Image) -> Image.Image:
    """Break up flat lighting on sage fleece with organic 3D wavy folds & candid flash depth."""
    # Zoom inward to crop away the stiff octagonal outer ring
    zoomed = crop_cover_square(im, OUT_SIZE, zoom_frac=0.82, offset_xy=(0.01, -0.01))
    arr = np.asarray(zoomed, dtype=np.float32)
    h, w, _ = arr.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = xx / w
    v = yy / h

    # Multi-frequency organic diagonal wavy folds & puffy mounds
    fold1 = np.sin((u * 2.9 + v * 2.1) * math.pi + np.sin(v * 3.8 * math.pi) * 0.85)
    fold2 = np.cos((u * 4.4 - v * 3.3) * math.pi + np.cos(u * 3.2 * math.pi) * 0.70)
    mound = np.sin((u * 1.8 - v * 1.4) * math.pi + 0.6)
    relief = 0.50 * fold1 + 0.30 * fold2 + 0.20 * mound  # roughly [-1, 1]

    # Deep dark valleys + brighter flash-lit crests
    shade_mul = np.clip(1.0 + relief * 0.16, 0.74, 1.18)
    # Subtle candid flash hotspot near upper-center-left & natural edge falloff
    r2 = (u - 0.44) ** 2 + (v - 0.40) ** 2
    flash_falloff = np.clip(1.08 - r2 * 0.42, 0.76, 1.09)
    arr *= (shade_mul * flash_falloff)[..., None]

    # Boost micro-contrast for chunkier, deeper curly sherpa tufts
    blurred_mid = np.asarray(
        Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)),
        dtype=np.float32,
    )
    arr = arr + (arr - blurred_mid) * 0.42
    arr = np.clip(arr, 0, 255)
    arr = add_fairy_bloom(arr, threshold=215.0, strength=0.45)

    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
    out = ImageEnhance.Contrast(out).enhance(1.12)
    out = ImageEnhance.Color(out).enhance(1.06)
    return out


def enhance_rumpled_pink(im: Image.Image) -> Image.Image:
    """Light candid-flash polish on the already deeply rumpled coral-pink fur plate."""
    sq = crop_cover_square(im, OUT_SIZE, zoom_frac=0.96)
    arr = np.asarray(sq, dtype=np.float32)
    arr = add_fairy_bloom(arr, threshold=222.0, strength=0.38)
    # Slight warm coral depth without losing deep shadowed valleys
    arr[..., 0] = np.clip(arr[..., 0] * 1.03, 0, 255)
    arr[..., 2] = np.clip(arr[..., 2] * 0.97, 0, 255)
    out = Image.fromarray(arr.astype(np.uint8), mode="RGB")
    out = ImageEnhance.Contrast(out).enhance(1.08)
    return out


def solve_perspective_coeffs(src_pts: List[Tuple[float, float]], dst_pts: List[Tuple[float, float]]) -> Tuple[float, ...]:
    """Compute Pillow Image.PERSPECTIVE coefficients mapping dst -> src."""
    matrix = []
    for (sx, sy), (dx, dy) in zip(src_pts, dst_pts):
        matrix.append([dx, dy, 1, 0, 0, 0, -sx * dx, -sx * dy])
        matrix.append([0, 0, 0, dx, dy, 1, -sy * dx, -sy * dy])
    A = np.array(matrix, dtype=np.float64)
    B = np.array(src_pts, dtype=np.float64).reshape(8)
    coeffs = np.linalg.solve(A, B)
    return tuple(float(x) for x in coeffs)


def apply_realistic_metal_optics(
    card_rgba: Image.Image,
    target_w: int,
    ambient_tint: Tuple[float, float, float] = (255, 240, 222),
    flash_strength: float = 1.0,
    perspective_shift: Tuple[float, float, float, float] = (0.0, 0.0, 0.0, 0.0),
    grain_sigma: float = 2.0,
    seed: int = 11,
) -> Image.Image:
    """Apply candid-flash glossy metal reflection, bevel rim, sensor grain & subtle 3D warp."""
    cw, ch = card_rgba.size
    target_h = int(round(ch * (target_w / cw)))
    card = card_rgba.resize((target_w, target_h), Image.LANCZOS).convert("RGBA")
    arr = np.asarray(card, dtype=np.float32)
    alpha = arr[..., 3] / 255.0

    yy, xx = np.mgrid[0:target_h, 0:target_w].astype(np.float32)
    u = xx / max(1.0, target_w - 1.0)
    v = yy / max(1.0, target_h - 1.0)

    # 1. Candid-flash glossy reflection (stronger diagonal sheen + warm-white hotspot top-left)
    hotspot = np.exp(-(((u - 0.24) / 0.36) ** 2 + ((v - 0.20) / 0.34) ** 2))
    ridge = np.exp(-(((u * 0.80 + v * 0.60) - 0.34) / 0.19) ** 2)
    secondary = 0.35 * np.exp(-(((u * 0.80 + v * 0.60) - 0.86) / 0.14) ** 2)
    glare = (hotspot * 20.0 + ridge * 17.0 + secondary * 11.0) * flash_strength

    # Subtle darkening falloff toward bottom edge where card tucks into fur shadow
    edge_falloff = np.clip(1.02 - 0.08 * (v ** 2.2) - 0.04 * ((u - 0.35) ** 2), 0.90, 1.03)
    arr[..., :3] = arr[..., :3] * edge_falloff[..., None] + glare[..., None] * alpha[..., None]

    # Gentle warm ambient environment color reflection (2.5%)
    tint = np.array(ambient_tint, dtype=np.float32)
    arr[..., :3] = arr[..., :3] * 0.975 + tint[None, None, :] * 0.025

    # 2. Match camera sensor grain so card feels photographed, NOT crisp digital vector
    rng = np.random.default_rng(seed)
    grain = rng.normal(0.0, grain_sigma, size=(target_h, target_w, 1)).astype(np.float32)
    arr[..., :3] = np.clip(arr[..., :3] + grain * alpha[..., None], 0, 255)

    # 3. Crisp physical metallic rim bevel (lit upper-left silver highlight, dark lower-right thickness)
    a_img = card.split()[3]
    inner_a = np.asarray(a_img.filter(ImageFilter.MinFilter(3)), dtype=np.float32) / 255.0
    rim = np.clip(alpha - inner_a, 0.0, 1.0)
    tl_w = np.clip(1.0 - (u * 0.8 + v * 0.8), 0.0, 1.0)
    br_w = np.clip((u * 0.8 + v * 0.8) - 0.45, 0.0, 1.0)
    arr[..., :3] = np.clip(
        arr[..., :3] + rim[..., None] * (tl_w[..., None] * 62.0 - br_w[..., None] * 48.0),
        0,
        255,
    )

    out = Image.fromarray(arr.astype(np.uint8), mode="RGBA")

    # 4. Subtle 3D keystone perspective warp (card resting slightly tilted on bumpy mounds)
    if any(abs(s) > 0.1 for s in perspective_shift):
        dtl, dtr, dbr, dbl = perspective_shift
        pad = 24
        W, H = target_w + pad * 2, target_h + pad * 2
        padded = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        padded.paste(out, (pad, pad))
        src_pts = [
            (pad, pad),
            (pad + target_w, pad),
            (pad + target_w, pad + target_h),
            (pad, pad + target_h),
        ]
        dst_pts = [
            (pad + dtl, pad - dtl * 0.5),
            (pad + target_w - dtr, pad + dtr * 0.7),
            (pad + target_w + dbr, pad + target_h - dbr * 0.3),
            (pad - dbl, pad + target_h + dbl * 0.4),
        ]
        coeffs = solve_perspective_coeffs(src_pts, dst_pts)
        out = padded.transform((W, H), Image.PERSPECTIVE, coeffs, resample=Image.BICUBIC)
        bb = out.getbbox()
        if bb:
            out = out.crop(bb)

    return out


def paste_card_with_deep_shadow(
    canvas: Image.Image,
    card_rgba: Image.Image,
    center_xy: Tuple[int, int],
    angle_deg: float,
    shadow_tint: Tuple[int, int, int] = (24, 9, 10),
    shadow_dx: int = 18,
    shadow_dy: int = 23,
    shadow_strength: float = 1.0,
) -> Tuple[int, int, Image.Image]:
    """Composite a raised metal card with deep pile-depression + directional flash shadow."""
    rotated = card_rgba.rotate(angle_deg, resample=Image.BICUBIC, expand=True)
    rw, rh = rotated.size
    px = center_xy[0] - rw // 2
    py = center_xy[1] - rh // 2
    alpha = rotated.split()[3]

    # 3-tier heavy shadow for unmistakable physical weight in fluffy fur:
    #   1) wide fur-depression trough under card
    #   2) crisp directional smartphone-flash cast shadow
    #   3) dark crevice contact occlusion right at the metal edge
    layers = [
        (42, int(round(120 * shadow_strength)), int(shadow_dx * 0.45), int(shadow_dy * 0.90), shadow_tint),
        (17, int(round(178 * shadow_strength)), shadow_dx, shadow_dy, tuple(max(0, c - 10) for c in shadow_tint)),
        (5, int(round(220 * shadow_strength)), max(4, shadow_dx // 3), max(5, shadow_dy // 3), (6, 4, 4)),
    ]
    for blur_r, peak_a, dx, dy, tint in layers:
        peak_a = min(245, peak_a)
        pad = blur_r * 2 + 8
        sh = Image.new("RGBA", (rw + pad * 2, rh + pad * 2), (0, 0, 0, 0))
        m_arr = (np.asarray(alpha, dtype=np.float32) * (peak_a / 255.0)).astype(np.uint8)
        solid = Image.new("RGBA", (rw, rh), (*tint, 255))
        solid.putalpha(Image.fromarray(m_arr, mode="L"))
        sh.paste(solid, (pad, pad), solid)
        sh = sh.filter(ImageFilter.GaussianBlur(blur_r))
        canvas.alpha_composite(sh, (px + dx - pad, py + dy - pad))

    canvas.alpha_composite(rotated, (px, py))
    return (px, py, rotated)


def apply_spiky_fur_overlap(
    canvas: Image.Image,
    backdrop_rgb: Image.Image,
    card_pos: Tuple[int, int],
    rotated_card: Image.Image,
    tuft_profile_fn,
    kind: str = "long_fur",
    seed: int = 37,
) -> None:
    """Physically realistic organic fur/fleece overlap ON TOP of the lower card edge.

    - For `long_fur`: renders 2x-supersampled curved, fanned silky hair clumps sampled from
      the actual backdrop fur colors directly below the card edge (2–3 natural uneven tufts,
      NOT a repetitive sawtooth fence), plus subtle root micro-shadows on the card.
    - For `sherpa`: extracts genuine rounded curly fleece clumps via 2D luminance-thresholded
      organic blobs pressing softly up over 2–3 contact spots along the card edge.
    """
    px, py = card_pos
    rw, rh = rotated_card.size
    a = np.asarray(rotated_card.split()[3], dtype=np.float32) / 255.0
    opaque = a > 0.35

    col_has = opaque.any(axis=0)
    if not col_has.any():
        return
    xs_valid = np.where(col_has)[0]
    x_min_c, x_max_c = int(xs_valid[0]), int(xs_valid[-1])
    rev_idx = rh - 1 - np.argmax(opaque[::-1, :], axis=0)
    bottom_y = np.where(col_has, rev_idx, -1)

    bd_np = np.asarray(backdrop_rgb, dtype=np.float32)
    rng = np.random.default_rng(seed)

    # Full-card-area RGBA overlay (drawn at 1x or 2x supersampled)
    if kind == "long_fur":
        ss = 2
        ow, oh = rw * ss, rh * ss
        ov = Image.new("RGBA", (ow, oh), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)

        span_w = max(1, x_max_c - x_min_c)
        # Define 2-3 natural bushy clump centers based on tuft_profile_fn peaks
        ts = np.linspace(0.05, 0.95, 60)
        vals = np.array([float(tuft_profile_fn(float(t))) for t in ts])
        # Find local busy zones (skip flat low areas so the card edge stays cleanly visible!)
        clump_centers = []
        for idx_c in range(len(ts)):
            if vals[idx_c] > 42.0:
                if not clump_centers or abs(ts[idx_c] - clump_centers[-1][0]) > 0.22:
                    clump_centers.append((float(ts[idx_c]), float(vals[idx_c])))
                elif vals[idx_c] > clump_centers[-1][1]:
                    clump_centers[-1] = (float(ts[idx_c]), float(vals[idx_c]))

        if not clump_centers:
            clump_centers = [(0.25, 75.0), (0.76, 85.0)]

        # Also scatter tiny wispy individual edge hairs softly near bottom rim
        for center_t, max_len in clump_centers:
            cx_local = int(round(x_min_c + center_t * span_w))
            clump_spread = int(round(span_w * rng.uniform(0.085, 0.135)))
            # Draw 2 layers: under-clump (denser, darker rosy base) + top wispy silky hairs (brighter flash-lit tips)
            for layer_i in range(2):
                n_strands = int(round(clump_spread * (2.6 if layer_i == 0 else 1.9)))
                # Dominant natural sweep angle of this clump (like fur pushed sideways by card)
                base_lean = float(rng.uniform(-0.42, 0.42))
                for _ in range(n_strands):
                    dx = float(rng.normal(0.0, clump_spread * 0.48))
                    x0 = int(round(cx_local + dx))
                    if x0 < x_min_c + 8 or x0 > x_max_c - 8:
                        continue
                    by = int(bottom_y[x0])
                    if by < 0:
                        continue
                    # Distance falloff from clump center for soft mound shape
                    dist_f = math.exp(-((dx / max(1.0, clump_spread * 0.65)) ** 2))
                    if dist_f < 0.08:
                        continue
                    # Start slightly BELOW the card edge so root grows seamlessly from the blanket!
                    start_y = by + int(round(rng.uniform(2, 18)))
                    # Sample real backdrop fur pixel right beneath the card edge!
                    sx = max(0, min(OUT_SIZE - 1, px + x0 + int(rng.integers(-12, 13))))
                    sy = max(0, min(OUT_SIZE - 1, py + by + int(rng.integers(4, 34))))
                    base_rgb = bd_np[sy, sx].copy()

                    if layer_i == 0:
                        # Deeper shadowed base tuft for volume
                        base_rgb *= float(rng.uniform(0.76, 0.96))
                        length = max_len * dist_f * float(rng.uniform(0.45, 0.92))
                        lw_px = float(rng.uniform(2.8, 5.2))
                        peak_alpha = int(round(rng.uniform(185, 240)))
                    else:
                        # Silky flash-lit individual top hairs shooting outward in natural curves
                        base_rgb = base_rgb * float(rng.uniform(1.04, 1.24)) + float(rng.uniform(6, 18))
                        length = max_len * dist_f * float(rng.uniform(0.65, 1.32))
                        lw_px = float(rng.uniform(1.2, 2.5))
                        peak_alpha = int(round(rng.uniform(155, 225)))

                    col = tuple(int(np.clip(c, 0, 255)) for c in base_rgb)
                    # Fan outward from center of clump with gentle organic curl
                    fan = (dx / max(1.0, clump_spread)) * 0.55
                    ang = base_lean + fan + float(rng.uniform(-0.34, 0.34))
                    curve = float(rng.uniform(-0.26, 0.26)) * length

                    # Quadratic bezier points sampled into tapered segments
                    n_seg = 6
                    pts = []
                    for k in range(n_seg + 1):
                        u = k / n_seg
                        # Curve gracefully upward & sideways
                        vx = math.sin(ang) * length * u + curve * (u * u)
                        vy = -math.cos(ang) * length * u
                        pts.append(((x0 + vx) * ss, (start_y + vy) * ss))

                    for k in range(n_seg):
                        u = k / n_seg
                        seg_w = max(1, int(round(lw_px * ss * (1.0 - 0.80 * u))))
                        seg_a = int(round(peak_alpha * (1.0 - 0.55 * (u ** 1.8))))
                        dr.line([pts[k], pts[k + 1]], fill=(*col, seg_a), width=seg_w)

        ov_ds = ov.resize((rw, rh), Image.LANCZOS)
        # Clip softly inside card (+ tiny 6px overflow below root so it merges into blanket)
        a_dil = np.asarray(rotated_card.split()[3].filter(ImageFilter.MaxFilter(11)), dtype=np.float32) / 255.0
        ov_arr = np.asarray(ov_ds, dtype=np.float32)
        ov_arr[..., 3] *= a_dil
        fur_layer = Image.fromarray(np.clip(ov_arr, 0, 255).astype(np.uint8), mode="RGBA")

        # Soft micro-shadow cast by the fur clumps onto the metal card surface
        sh_a = (np.asarray(fur_layer.split()[3].filter(ImageFilter.GaussianBlur(7.5)), dtype=np.float32) * 0.48 * a).astype(np.uint8)
        sh_layer = Image.new("RGBA", (rw, rh), (32, 10, 12, 255))
        sh_layer.putalpha(Image.fromarray(sh_a, mode="L"))
        canvas.alpha_composite(sh_layer, (px, py - 5))
        canvas.alpha_composite(fur_layer, (px, py))
        return

    # kind == "sherpa": genuine soft rounded curly-fleece clumps at 2-3 contact zones
    # (NO sawtooth fence!)
    span_w = max(1, x_max_c - x_min_c)
    mask_2d = np.zeros((rh, rw), dtype=np.float32)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)

    # Pick 3-4 irregular organic fleece puff clusters along lower edge
    puff_centers = [(0.17, 26.0, 52.0), (0.39, 18.0, 44.0), (0.74, 28.0, 62.0), (0.89, 16.0, 38.0)]
    for t_c, height_c, rad_x in puff_centers:
        cx_l = x_min_c + (t_c + float(rng.uniform(-0.025, 0.025))) * span_w
        ix = max(0, min(rw - 1, int(round(cx_l))))
        by = int(bottom_y[ix])
        if by < 0:
            continue
        # Cluster of 5-7 overlapping small round curly sherpa tufts
        for _ in range(7):
            ox = cx_l + float(rng.normal(0.0, rad_x * 0.48))
            oy = by - float(rng.uniform(0.0, height_c * 0.65))
            rx = float(rng.uniform(9.0, 18.0))
            ry = float(rng.uniform(8.0, 16.0))
            dist2 = ((xx - ox) / rx) ** 2 + ((yy - oy) / ry) ** 2
            blob = np.clip(1.0 - dist2, 0.0, 1.0) ** 0.7
            mask_2d = np.maximum(mask_2d, blob)

    # Multiply by real high-frequency curly fleece luminance pattern from just below the card edge
    bx0, by0 = max(0, px), max(0, py)
    bx1, by1 = min(OUT_SIZE, px + rw), min(OUT_SIZE, py + rh)
    if bx1 <= bx0 or by1 <= by0:
        return
    full_patch = np.zeros((rh, rw, 3), dtype=np.float32)
    full_patch[by0 - py : by1 - py, bx0 - px : bx1 - px] = bd_np[by0:by1, bx0:bx1]
    patch_img = Image.fromarray(np.clip(full_patch, 0, 255).astype(np.uint8), mode="RGB")

    # Use slightly shifted source texture right underneath edge so it genuinely shows real sage fleece curls
    src_y0 = min(OUT_SIZE - 80, py + int(np.median(bottom_y[bottom_y > 0])))
    curl_strip = backdrop_rgb.crop((max(0, px), max(0, src_y0 - 20), min(OUT_SIZE, px + rw), min(OUT_SIZE, src_y0 + 75)))
    curl_np = np.asarray(curl_strip.resize((rw, rh), Image.LANCZOS), dtype=np.float32)
    # Blend real edge patch with curly strip luminance
    lum_c = curl_np[..., 0] * 0.3 + curl_np[..., 1] * 0.55 + curl_np[..., 2] * 0.15
    tex_gate = np.clip((lum_c - np.percentile(lum_c, 22)) / max(1.0, (np.percentile(lum_c, 88) - np.percentile(lum_c, 22))), 0.35, 1.0)
    final_m = np.clip(mask_2d * tex_gate * 1.15, 0.0, 1.0) * a
    m_img = Image.fromarray(np.clip(final_m * 255.0, 0, 255).astype(np.uint8), mode="L").filter(ImageFilter.GaussianBlur(0.8))

    out_patch = ImageEnhance.Contrast(patch_img).enhance(1.12).convert("RGBA")
    out_patch.putalpha(m_img)

    # Soft micro-shadow cast by curly fleece clumps onto metal card
    sh_a = (np.asarray(m_img.filter(ImageFilter.GaussianBlur(5.0)), dtype=np.float32) * 0.42 * a).astype(np.uint8)
    sh_layer = Image.new("RGBA", (rw, rh), (14, 20, 18, 255))
    sh_layer.putalpha(Image.fromarray(sh_a, mode="L"))
    canvas.alpha_composite(sh_layer, (px, py - 4))
    canvas.alpha_composite(out_patch, (px, py))


# Safe horizontal height profiles along card bottom (t=0 left corner -> t=1 right corner)
def front_profile_pink(t: float) -> float:
    # Tall spiky pink fur on lower-left/mid-left photo edge; gentle trim under couple names on right
    left_clump = 92.0 * math.exp(-((t - 0.19) / 0.16) ** 2)
    mid_clump = 68.0 * math.exp(-((t - 0.47) / 0.13) ** 2)
    right_trim = 34.0 * math.exp(-((t - 0.78) / 0.22) ** 2)
    edge_base = 16.0 * (1.0 - 0.35 * abs(t - 0.5))
    return max(14.0, left_clump + mid_clump + right_trim + edge_base)


def back_profile_pink(t: float) -> float:
    # Keep "since 06.21.2019" (left half, t=0.08..0.52) crisp; big lush fur tufts on empty right half!
    left_trim = 24.0 * math.exp(-((t - 0.22) / 0.22) ** 2)
    right_big = 112.0 * math.exp(-((t - 0.74) / 0.18) ** 2)
    far_right = 66.0 * math.exp(-((t - 0.92) / 0.12) ** 2)
    edge_base = 14.0
    return max(14.0, left_trim + right_big + far_right + edge_base)


def front_profile_sage(t: float) -> float:
    # Curly sherpa tufts slightly lower than long pink fur, still visibly nestled over the rim
    left_clump = 46.0 * math.exp(-((t - 0.18) / 0.17) ** 2)
    mid_clump = 36.0 * math.exp(-((t - 0.48) / 0.14) ** 2)
    right_trim = 22.0 * math.exp(-((t - 0.78) / 0.22) ** 2)
    return max(10.0, left_clump + mid_clump + right_trim + 10.0)


def back_profile_sage(t: float) -> float:
    left_trim = 18.0 * math.exp(-((t - 0.24) / 0.22) ** 2)
    right_big = 54.0 * math.exp(-((t - 0.74) / 0.18) ** 2)
    far_right = 34.0 * math.exp(-((t - 0.92) / 0.12) ** 2)
    return max(10.0, left_trim + right_big + far_right + 9.0)


def composite_optional_overlay(canvas: Image.Image, overlay_path: Optional[Path]) -> None:
    """Composite a real photographed foreground fur/fleece RGBA overlay on top of cards."""
    if overlay_path is None or not overlay_path.exists():
        return
    ov = Image.open(overlay_path).convert("RGBA")
    if ov.size != canvas.size:
        ov = ov.resize(canvas.size, Image.LANCZOS)
    canvas.alpha_composite(ov, (0, 0))


def render_scene_01_sage_stars(backdrop: Image.Image, front: Image.Image, back: Image.Image, bg_seed: int, save_masks: bool = False) -> Image.Image:
    canvas = backdrop.convert("RGBA")
    f_card = apply_realistic_metal_optics(
        front, target_w=920, ambient_tint=(215, 228, 220), flash_strength=0.95,
        perspective_shift=(5.0, -2.0, 4.0, 2.0), grain_sigma=2.2, seed=bg_seed * 10 + 1,
    )
    b_card = apply_realistic_metal_optics(
        back, target_w=920, ambient_tint=(215, 228, 220), flash_strength=0.95,
        perspective_shift=(-3.0, 5.0, 2.0, 4.0), grain_sigma=2.2, seed=bg_seed * 10 + 2,
    )
    bx, by, brot = paste_card_with_deep_shadow(
        canvas, b_card, center_xy=(980, 1110), angle_deg=6.0,
        shadow_tint=(12, 18, 16), shadow_dx=17, shadow_dy=22, shadow_strength=1.12,
    )
    fx, fy, frot = paste_card_with_deep_shadow(
        canvas, f_card, center_xy=(625, 505), angle_deg=-7.0,
        shadow_tint=(12, 18, 16), shadow_dx=19, shadow_dy=24, shadow_strength=1.16,
    )
    if save_masks:
        m_f = Image.new("L", (OUT_SIZE, OUT_SIZE), 0)
        m_f.paste(frot.split()[3], (fx, fy))
        m_f.save(SCENES_DIR / "_mask_01_front.png")
        m_b = Image.new("L", (OUT_SIZE, OUT_SIZE), 0)
        m_b.paste(brot.split()[3], (bx, by))
        m_b.save(SCENES_DIR / "_mask_01_back.png")
    composite_optional_overlay(canvas, SCENES_DIR / "overlay_01_sage_stars.png")
    return canvas


def render_scene_02_pink_fur(backdrop: Image.Image, front: Image.Image, back: Image.Image, bg_seed: int, save_masks: bool = False) -> Image.Image:
    canvas = backdrop.convert("RGBA")
    f_card = apply_realistic_metal_optics(
        front, target_w=920, ambient_tint=(255, 214, 206), flash_strength=1.18,
        perspective_shift=(6.0, -3.0, 5.0, 2.0), grain_sigma=2.4, seed=bg_seed * 10 + 5,
    )
    b_card = apply_realistic_metal_optics(
        back, target_w=920, ambient_tint=(255, 214, 206), flash_strength=1.18,
        perspective_shift=(-4.0, 6.0, 3.0, 5.0), grain_sigma=2.4, seed=bg_seed * 10 + 6,
    )
    bx, by, brot = paste_card_with_deep_shadow(
        canvas, b_card, center_xy=(965, 1085), angle_deg=6.5,
        shadow_tint=(38, 11, 13), shadow_dx=18, shadow_dy=24, shadow_strength=1.16,
    )
    fx, fy, frot = paste_card_with_deep_shadow(
        canvas, f_card, center_xy=(630, 505), angle_deg=-6.5,
        shadow_tint=(38, 11, 13), shadow_dx=20, shadow_dy=25, shadow_strength=1.20,
    )
    if save_masks:
        m_f = Image.new("L", (OUT_SIZE, OUT_SIZE), 0)
        m_f.paste(frot.split()[3], (fx, fy))
        m_f.save(SCENES_DIR / "_mask_02_front.png")
        m_b = Image.new("L", (OUT_SIZE, OUT_SIZE), 0)
        m_b.paste(brot.split()[3], (bx, by))
        m_b.save(SCENES_DIR / "_mask_02_back.png")
    composite_optional_overlay(canvas, SCENES_DIR / "overlay_02_pink_fur.png")
    return canvas


def render_scene_03_sage_wallet(backdrop: Image.Image, front: Image.Image, back: Image.Image, bg_seed: int, save_masks: bool = False) -> Image.Image:
    canvas = backdrop.convert("RGBA")
    f_card = apply_realistic_metal_optics(
        front, target_w=850, ambient_tint=(228, 224, 218), flash_strength=1.0, grain_sigma=2.1, seed=bg_seed * 10 + 9
    )
    b_card = apply_realistic_metal_optics(
        back, target_w=850, ambient_tint=(228, 224, 218), flash_strength=1.0, grain_sigma=2.1, seed=bg_seed * 10 + 10
    )
    paste_card_with_deep_shadow(
        canvas, b_card, center_xy=(520, 1110), angle_deg=-4.5,
        shadow_tint=(12, 18, 16), shadow_dx=16, shadow_dy=21, shadow_strength=1.08,
    )
    paste_card_with_deep_shadow(
        canvas, f_card, center_xy=(760, 535), angle_deg=2.5,
        shadow_tint=(12, 18, 16), shadow_dx=17, shadow_dy=22, shadow_strength=1.08,
    )
    composite_optional_overlay(canvas, SCENES_DIR / "overlay_03_sage_wallet.png")
    return canvas


def render_scene_04_sage_cozy(backdrop: Image.Image, front: Image.Image, back: Image.Image, bg_seed: int, save_masks: bool = False) -> Image.Image:
    canvas = backdrop.convert("RGBA")
    f_card = apply_realistic_metal_optics(
        front, target_w=950, ambient_tint=(220, 228, 220), flash_strength=1.1,
        perspective_shift=(5.0, -3.0, 4.0, 2.0), grain_sigma=2.2, seed=bg_seed * 10 + 12,
    )
    b_card = apply_realistic_metal_optics(
        back, target_w=950, ambient_tint=(220, 228, 220), flash_strength=1.1,
        perspective_shift=(-3.0, 5.0, 2.0, 4.0), grain_sigma=2.2, seed=bg_seed * 10 + 13,
    )
    paste_card_with_deep_shadow(
        canvas, b_card, center_xy=(990, 1105), angle_deg=7.5,
        shadow_tint=(12, 18, 16), shadow_dx=18, shadow_dy=23, shadow_strength=1.14,
    )
    paste_card_with_deep_shadow(
        canvas, f_card, center_xy=(615, 500), angle_deg=-8.0,
        shadow_tint=(12, 18, 16), shadow_dx=20, shadow_dy=25, shadow_strength=1.18,
    )
    composite_optional_overlay(canvas, SCENES_DIR / "overlay_04_sage_cozy.png")
    return canvas


RENDERERS = {
    "01_sage_stars": render_scene_01_sage_stars,
    "02_pink_fur": render_scene_02_pink_fur,
    "03_sage_wallet": render_scene_03_sage_wallet,
    "04_sage_cozy": render_scene_04_sage_cozy,
}


def build_showcase(grid_items: List[Tuple[str, List[Tuple[str, Path]]]], out_paths: List[Path]) -> None:
    if not grid_items or not grid_items[0][1]:
        return
    cols = len(grid_items[0][1])
    rows = len(grid_items)
    cell = 540
    pad, gx, gy, hdr_h, lbl_h = 28, 18, 22, 74, 30
    W = pad * 2 + cols * cell + (cols - 1) * gx
    H = pad + hdr_h + rows * (lbl_h + cell) + (rows - 1) * gy + pad

    sheet = Image.new("RGB", (W, H), (242, 239, 234))
    dr = ImageDraw.Draw(sheet)
    try:
        f_title = ImageFont.truetype("georgiab.ttf", 28)
        f_sub = ImageFont.truetype("consola.ttf", 15)
        f_lbl = ImageFont.truetype("consolab.ttf", 14)
    except Exception:
        f_title = f_sub = f_lbl = ImageFont.load_default()

    total_pngs = rows * cols
    dr.text((pad, 18), f"Mau 21 Mockup Showcase v2 ({total_pngs} PNGs — Realistic Flash & Fur Overlap)", fill=(34, 28, 24), font=f_title)
    dr.text((pad, 52), "Source: D:\\Con Qua\\Mau 21\\bg1..bg3.png  |  Rumpled 3D Relief + Deep Shadows + Overlapping Tufts", fill=(95, 90, 84), font=f_sub)

    for r_idx, (bg_label, items) in enumerate(grid_items):
        y0 = pad + hdr_h + r_idx * (lbl_h + cell + gy)
        for c_idx, (scene_title, img_path) in enumerate(items):
            x0 = pad + c_idx * (cell + gx)
            dr.text((x0, y0 + 5), f"{bg_label} · {scene_title}", fill=(40, 35, 32), font=f_lbl)
            thumb = Image.open(img_path).convert("RGB").resize((cell, cell), Image.LANCZOS)
            sheet.paste(thumb, (x0, y0 + lbl_h))

    for out_p in out_paths:
        sheet.save(out_p, "JPEG", quality=91, optimize=True)
        print(f"[SHOWCASE] Saved {out_p} ({out_p.stat().st_size / 1024:.1f} KB)")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    active_scenes = []
    for key, stem, title in SCENE_SPECS:
        path = find_scene(stem)
        if path is not None:
            active_scenes.append((key, title, path))
        else:
            print(f"[SKIP] Missing backdrop plate: scenes/{stem}.*")

    if not active_scenes:
        raise RuntimeError(f"No backdrop plates found in {SCENES_DIR}")

    loaded_scenes: Dict[str, Image.Image] = {}
    for key, _title, p in active_scenes:
        raw = Image.open(p).convert("RGB")
        if key == "01_sage_stars":
            loaded_scenes[key] = sculpt_rumpled_sage(raw)
        elif key == "02_pink_fur":
            loaded_scenes[key] = enhance_rumpled_pink(raw)
        else:
            loaded_scenes[key] = crop_cover_square(raw, OUT_SIZE)

    grid_items: List[Tuple[str, List[Tuple[str, Path]]]] = []
    for bg_idx, bg_id in enumerate(("bg1", "bg2", "bg3"), start=1):
        src_path = SRC_DIR / f"{bg_id}.png"
        if not src_path.exists():
            raise FileNotFoundError(f"Missing source card PNG: {src_path}")
        full = Image.open(src_path).convert("RGBA")
        front = full.crop(FRONT_BOX)
        back = full.crop(BACK_BOX)

        row_entries: List[Tuple[str, Path]] = []
        for key, title, _p in active_scenes:
            out_img = RENDERERS[key](loaded_scenes[key], front, back, bg_idx, save_masks=(bg_idx == 1))
            out_file = OUT_DIR / f"{bg_id}_mockup_{key}.png"
            out_img.convert("RGB").save(out_file, "PNG", optimize=True)
            print(f"[OK] {out_file} ({out_file.stat().st_size / (1024 * 1024):.2f} MB)")
            row_entries.append((title, out_file))
        grid_items.append((bg_id, row_entries))

    build_showcase(grid_items, [OUT_DIR / "MOCKUP_SHOWCASE.jpg", HERE / "MOCKUP_SHOWCASE.jpg"])
    print(f"[DONE] Rendered {len(grid_items) * len(active_scenes)} upgraded realistic mockup PNG(s) into {OUT_DIR}")


if __name__ == "__main__":
    main()
