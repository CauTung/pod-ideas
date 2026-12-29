#!/usr/bin/env python3
"""Photorealistic Listing Mockup Compositing Engine & CLI (Zero-Synthetic Realism).

Distilled from the Clean-Scene-First & Zero-Synthetic optical compositing pipeline.
Eliminates the fake " pasted digital sticker" look when placing transparent POD print
exports (wallet cards, plaques, acrylic/wood clips, ornaments) onto real photographed
listing scenes:
  1. 100% photo-driven surface/fur relief map & Sobel displacement field (`cv2.remap`)
     so cast shadows break organically along real fibers/grain.
  2. Multi-tier true `Multiply` physical shadows preserving 100% underlying texture
     (never opaque muddy gray alpha shadows).
  3. Camera & flash optics match: subtle ~1.5% 3D keystone tilt, directional flash
     falloff, specular sheen, perimeter bounce light, lifted photographic black floor
     & soft white roll-off, 0.45 px lens PSF blur, 0.5 mm rim bevel, and fine sensor grain.
  4. Zero-synthetic bottom contact plush wisps (pulls real underlying pixels from clean_bg),
     adjacent warm LED `Screen` light spill, foreground RGBA occlusion (e.g. leather wallet
     pocket), and CIE-Lab + Squared-Hanning clean-plate patch blending helpers.

Unicode-safe Windows I/O: uses PIL (`Image.open` / `Image.save`) for all disk reads/writes.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


@dataclass(frozen=True)
class ShadowTier:
    dx: float
    dy: float
    sigma: float
    strength: float
    tint_factor: Tuple[float, float, float] = (0.24, 0.26, 0.28)
    warp_amount: float = 0.0
    valley_mod: bool = True


DEFAULT_PLUSH_SHADOW_TIERS: Tuple[ShadowTier, ...] = (
    ShadowTier(dx=2.0, dy=4.5, sigma=3.2, strength=0.62, tint_factor=(0.18, 0.20, 0.22), warp_amount=0.45, valley_mod=True),
    ShadowTier(dx=6.5, dy=13.0, sigma=11.0, strength=0.44, tint_factor=(0.24, 0.27, 0.28), warp_amount=0.85, valley_mod=True),
    ShadowTier(dx=14.0, dy=26.0, sigma=26.0, strength=0.24, tint_factor=(0.30, 0.34, 0.35), warp_amount=1.0, valley_mod=False),
)


# ---------------------------------------------------------------------------
# Clean-Plate Preparation Helpers (CIE-Lab Matching & Squared-Hanning Tiling)
# ---------------------------------------------------------------------------

def lab_match_patch(patch_rgb: np.ndarray, target_mean_std: Tuple[np.ndarray, np.ndarray]) -> np.ndarray:
    """Match a real donor background patch in CIE-Lab (mean/std) to target clean surface."""
    p_lab = cv2.cvtColor(patch_rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    t_mean, t_std = target_mean_std
    out = np.empty_like(p_lab)
    for c in range(3):
        pm = float(p_lab[..., c].mean())
        ps = float(p_lab[..., c].std()) + 1e-5
        scale = np.clip(float(t_std[c]) / ps, 0.72, 1.32)
        out[..., c] = (p_lab[..., c] - pm) * scale + float(t_mean[c])
    out_u8 = np.clip(out, 0.0, 255.0).astype(np.uint8)
    return cv2.cvtColor(out_u8, cv2.COLOR_LAB2RGB)


def tile_variance_preserving_bed(
    height: int,
    width: int,
    patches_rgb: Sequence[np.ndarray],
    step: int = 115,
    seed: int = 11,
) -> np.ndarray:
    """Seamless full-contrast donor bed using zero-slope squared-Hanning windows + variance preservation."""
    if not patches_rgb:
        raise ValueError("patches_rgb must contain at least one clean donor patch")
    rng = np.random.default_rng(seed)
    means = np.stack([p.astype(np.float32).mean(axis=(0, 1)) for p in patches_rgb], axis=0)
    mu = means.mean(axis=0)[None, None, :]

    acc = np.zeros((height, width, 3), dtype=np.float32)
    w2_sum = np.zeros((height, width), dtype=np.float32)

    for y in range(-80, height + 80, step):
        for x in range(-80, width + 80, step):
            p = patches_rgb[int(rng.integers(0, len(patches_rgb)))]
            ph, pw, _ = p.shape
            sc = float(rng.uniform(0.95, 1.25))
            nw = max(180, int(round(pw * sc)))
            nh = max(180, int(round(ph * sc)))
            pr = cv2.resize(p, (nw, nh), interpolation=cv2.INTER_CUBIC).astype(np.float32)
            wy = np.power(np.hanning(nh), 1.6)[:, None]
            wx = np.power(np.hanning(nw), 1.6)[None, :]
            win = (wy * wx).astype(np.float32)

            cx = x + int(rng.integers(-36, 37))
            cy = y + int(rng.integers(-36, 37))
            x0, y0 = cx - nw // 2, cy - nh // 2
            sx0, sy0 = max(0, -x0), max(0, -y0)
            dx0, dy0 = max(0, x0), max(0, y0)
            cw = min(nw - sx0, width - dx0)
            ch = min(nh - sy0, height - dy0)
            if cw > 0 and ch > 0:
                ws = win[sy0 : sy0 + ch, sx0 : sx0 + cw]
                dev = pr[sy0 : sy0 + ch, sx0 : sx0 + cw] - mu
                acc[dy0 : dy0 + ch, dx0 : dx0 + cw] += dev * ws[..., None]
                w2_sum[dy0 : dy0 + ch, dx0 : dx0 + cw] += ws * ws

    denom = np.sqrt(np.maximum(w2_sum, 1e-6))[..., None]
    out = mu + acc / denom
    return np.clip(out, 0.0, 255.0).astype(np.uint8)


# ---------------------------------------------------------------------------
# Photo-Driven Relief, Multiply Shadows & Optical Realism
# ---------------------------------------------------------------------------

def compute_surface_relief(bg_rgb_f32: np.ndarray, disp_max: float = 6.5) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compute 100% photo-driven surface/fur relief height map and strand displacement field."""
    lum = (0.299 * bg_rgb_f32[..., 0] + 0.587 * bg_rgb_f32[..., 1] + 0.114 * bg_rgb_f32[..., 2]) / 255.0
    l_low = cv2.GaussianBlur(lum, (0, 0), 22.0)
    l_mid = cv2.GaussianBlur(lum, (0, 0), 2.2)
    relief = np.clip((l_mid - l_low) * 3.2 + 0.5, 0.0, 1.0).astype(np.float32)

    l_grad_src = cv2.GaussianBlur(lum, (0, 0), 4.0)
    gx = cv2.Sobel(l_grad_src, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(l_grad_src, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.hypot(gx, gy)
    scale = float(np.percentile(mag, 98.5)) + 1e-6
    disp_x = np.clip((gx / scale) * disp_max, -disp_max, disp_max).astype(np.float32)
    disp_y = np.clip((gy / scale) * disp_max, -disp_max, disp_max).astype(np.float32)
    return relief, disp_x, disp_y


def shift_and_blur(mask: np.ndarray, dx: float, dy: float, sigma: float) -> np.ndarray:
    h, w = mask.shape
    mat = np.float32([[1.0, 0.0, dx], [0.0, 1.0, dy]])
    shifted = cv2.warpAffine(
        mask, mat, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0.0
    )
    if sigma > 0.0:
        shifted = cv2.GaussianBlur(shifted, (0, 0), sigmaX=sigma, sigmaY=sigma, borderType=cv2.BORDER_CONSTANT)
    return shifted


def warp_mask_by_surface(
    mask: np.ndarray,
    disp_x: np.ndarray,
    disp_y: np.ndarray,
    grid_x: np.ndarray,
    grid_y: np.ndarray,
    amount: float = 1.0,
) -> np.ndarray:
    if amount <= 0.0:
        return mask
    map_x = (grid_x + disp_x * amount).astype(np.float32)
    map_y = (grid_y + disp_y * amount).astype(np.float32)
    return cv2.remap(mask, map_x, map_y, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0.0)


def apply_multiply_shadow(
    canvas_rgb_f32: np.ndarray,
    mask_f32: np.ndarray,
    tint_factor: Tuple[float, float, float],
    strength: float,
    relief: np.ndarray,
    valley_mod: bool = True,
) -> np.ndarray:
    tf = np.array(tint_factor, dtype=np.float32)
    mod = np.clip(1.22 - 0.44 * relief, 0.65, 1.25) if valley_mod else 1.0
    s = np.clip(mask_f32 * strength * mod, 0.0, 0.96)[..., None]
    return canvas_rgb_f32 * (1.0 - s * (1.0 - tf[None, None, :]))


def warp_rgba_bleed_free(arr_rgba_u8: np.ndarray, mat: np.ndarray, dst_wh: Tuple[int, int]) -> np.ndarray:
    """Perspective-warp RGBA without bright corner halos on dark rounded items.

    Fills RGB of transparent/edge pixels (alpha < 245) with the median RGB of
    opaque border pixels before INTER_CUBIC RGB warping, while warping alpha
    separately with INTER_LINEAR and zero border.
    """
    src = arr_rgba_u8.copy()
    alpha = src[..., 3]
    opaque = (alpha >= 245).astype(np.uint8)
    eroded = cv2.erode(opaque, np.ones((3, 3), dtype=np.uint8), iterations=1)
    border = (opaque > 0) & (eroded == 0)
    if np.any(border):
        border_rgb = np.median(src[..., :3][border], axis=0).astype(np.uint8)
    elif np.any(opaque > 0):
        border_rgb = np.median(src[..., :3][opaque > 0], axis=0).astype(np.uint8)
    else:
        border_rgb = np.array([0, 0, 0], dtype=np.uint8)
    src[..., :3][alpha < 245] = border_rgb

    warped_rgb = cv2.warpPerspective(
        src[..., :3],
        mat,
        dst_wh,
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )
    warped_a = cv2.warpPerspective(
        alpha,
        mat,
        dst_wh,
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=0,
    )
    return np.dstack([warped_rgb, warped_a]).astype(np.uint8)


def apply_subtle_keystone(item_rgba: Image.Image, tilt_side: str, ratio: float = 0.015) -> Image.Image:
    if tilt_side not in ("left", "right") or ratio <= 0.0:
        return item_rgba
    arr = np.asarray(item_rgba, dtype=np.uint8)
    h, w = arr.shape[:2]
    inset_x = round(w * ratio)
    inset_y = round(h * ratio)
    src = np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]])
    if tilt_side == "left":
        dst = np.float32([
            [inset_x * 0.4, 0],
            [w - 1 - inset_x, inset_y],
            [w - 1 - inset_x * 0.3, h - 1],
            [0, h - 1 - inset_y * 0.4],
        ])
    else:
        dst = np.float32([
            [inset_x, inset_y],
            [w - 1 - inset_x * 0.4, 0],
            [w - 1, h - 1 - inset_y * 0.4],
            [inset_x * 0.3, h - 1],
        ])
    mat = cv2.getPerspectiveTransform(src, dst)
    warped = warp_rgba_bleed_free(arr, mat, (w, h))
    return Image.fromarray(warped, mode="RGBA")


def apply_camera_optics(
    item_rgba: Image.Image,
    target_w: int,
    tilt_side: str = "none",
    bounce_rgb: Tuple[float, float, float] = (205.0, 210.0, 206.0),
    seed: int = 1,
    black_floor: Tuple[float, float, float] = (12.0, 12.0, 13.0),
    white_ceil: float = 246.0,
    neutral_bounce: bool = False,
) -> Image.Image:
    """Match digital RGBA print export to candid camera flash lighting, rim bevel, PSF & grain."""
    cw, ch = item_rgba.size
    target_h = max(1, int(round(ch * (target_w / float(cw)))))
    card = item_rgba.resize((target_w, target_h), Image.LANCZOS).convert("RGBA")
    arr = np.asarray(card, dtype=np.float32)
    alpha = arr[..., 3] / 255.0

    yy, xx = np.mgrid[0:target_h, 0:target_w].astype(np.float32)
    u = xx / max(1.0, target_w - 1.0)
    v = yy / max(1.0, target_h - 1.0)
    rgb = arr[..., :3]

    # 1. Directional lighting falloff (upper-left brighter, bottom-right dimmer)
    diag = np.clip(u * 0.58 + v * 0.42, 0.0, 1.0)
    gain = 1.032 * (1.0 - diag) + 0.922 * diag
    bias = 7.5 * (1.0 - diag) - 5.5 * diag
    rgb = rgb * gain[..., None] + bias[..., None]

    # 2. Gentle satin/metal specular sheen
    hotspot = np.exp(-(((u - 0.27) / 0.42) ** 2 + ((v - 0.22) / 0.38) ** 2))
    ridge = np.exp(-(((u * 0.78 + v * 0.62) - 0.36) / 0.21) ** 2)
    rgb = rgb + (hotspot * 12.0 + ridge * 8.5)[..., None]

    # 3. Distance-from-edge ambient environment bounce + subtle rim AO
    a_u8 = (alpha > 0.5).astype(np.uint8)
    dist = cv2.distanceTransform(a_u8, cv2.DIST_L2, 5).astype(np.float32)
    wrap_w = np.clip(1.0 - dist / 45.0, 0.0, 1.0)
    lum_card = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]) / 255.0
    if neutral_bounce:
        l_b = 0.299 * bounce_rgb[0] + 0.587 * bounce_rgb[1] + 0.114 * bounce_rgb[2]
        bounce = np.array((l_b, l_b, l_b), dtype=np.float32)
    else:
        bounce = np.array(bounce_rgb, dtype=np.float32)
    bounce_amt = (wrap_w * 0.046 * np.clip(lum_card * 1.15, 0.15, 1.0) + 0.015)[..., None]
    rgb = rgb * (1.0 - bounce_amt) + bounce[None, None, :] * bounce_amt

    br_edge = np.clip(1.0 - dist / 5.5, 0.0, 1.0) * np.clip((u * 0.55 + v * 0.45 - 0.30) / 0.70, 0.0, 1.0)
    rgb = rgb * (1.0 - br_edge[..., None] * 0.075)

    # 4. Photographic dynamic range (lifted black floor & soft highlight roll-off)
    bf = np.array(black_floor, dtype=np.float32)
    rgb = bf[None, None, :] + (np.clip(rgb, 0.0, 255.0) / 255.0) * (white_ceil - bf[None, None, :])

    # 5. Camera lens PSF softness (0.45 px)
    rgb = cv2.GaussianBlur(rgb.astype(np.float32), (0, 0), sigmaX=0.45, sigmaY=0.45)

    # 6. Physical 0.5 mm cut-edge bevel
    a_img = card.split()[3]
    inner_a = np.asarray(a_img.filter(ImageFilter.MinFilter(3)), dtype=np.float32) / 255.0
    rim = np.clip(alpha - inner_a, 0.0, 1.0)
    tl_w = np.clip(1.0 - (u * 0.85 + v * 0.85), 0.0, 1.0)
    br_w = np.clip((u * 0.85 + v * 0.85) - 0.75, 0.0, 1.0)
    rgb = rgb + (rim * tl_w)[..., None] * 35.0
    rgb = rgb * (1.0 - (rim * br_w)[..., None] * 0.28)

    # 7. Fine camera sensor grain
    rng = np.random.default_rng(seed)
    grain = rng.normal(0.0, 2.0, size=(target_h, target_w, 1)).astype(np.float32)
    rgb = np.clip(rgb + grain * alpha[..., None], 0.0, 255.0)

    out = Image.fromarray(np.dstack([rgb, arr[..., 3]]).clip(0, 255).astype(np.uint8), mode="RGBA")
    return apply_subtle_keystone(out, tilt_side=tilt_side)


def place_item_with_multiply_shadows(
    canvas_rgb_f32: np.ndarray,
    item_rgba: Image.Image,
    center_xy: Tuple[int, int],
    angle_deg: float,
    shadow_tiers: Iterable[ShadowTier],
    relief: np.ndarray,
    disp_x: np.ndarray,
    disp_y: np.ndarray,
    grid_x: np.ndarray,
    grid_y: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray]:
    rotated = item_rgba.rotate(angle_deg, resample=Image.BICUBIC, expand=True)
    rw, rh = rotated.size
    px = center_xy[0] - rw // 2
    py = center_xy[1] - rh // 2

    rot_arr = np.asarray(rotated, dtype=np.float32)
    h, w, _ = canvas_rgb_f32.shape
    item_rgb_full = np.zeros((h, w, 3), dtype=np.float32)
    item_a_full = np.zeros((h, w), dtype=np.float32)

    sx0, sy0 = max(0, -px), max(0, -py)
    dx0, dy0 = max(0, px), max(0, py)
    cw = min(rw - sx0, w - dx0)
    ch = min(rh - sy0, h - dy0)
    if cw > 0 and ch > 0:
        item_rgb_full[dy0 : dy0 + ch, dx0 : dx0 + cw] = rot_arr[sy0 : sy0 + ch, sx0 : sx0 + cw, :3]
        item_a_full[dy0 : dy0 + ch, dx0 : dx0 + cw] = rot_arr[sy0 : sy0 + ch, sx0 : sx0 + cw, 3] / 255.0

    for tier in shadow_tiers:
        m = shift_and_blur(item_a_full, dx=tier.dx, dy=tier.dy, sigma=tier.sigma)
        if tier.warp_amount > 0.0:
            m = warp_mask_by_surface(m, disp_x, disp_y, grid_x, grid_y, amount=tier.warp_amount)
        canvas_rgb_f32 = apply_multiply_shadow(
            canvas_rgb_f32,
            m,
            tint_factor=tier.tint_factor,
            strength=tier.strength,
            relief=relief,
            valley_mod=tier.valley_mod,
        )

    a3 = item_a_full[..., None]
    canvas_rgb_f32 = canvas_rgb_f32 * (1.0 - a3) + item_rgb_full * a3
    return canvas_rgb_f32, item_a_full


def apply_plush_bottom_wisps(
    canvas_rgb_f32: np.ndarray,
    clean_bg_rgb_f32: np.ndarray,
    item_mask_f32: np.ndarray,
    relief: np.ndarray,
    fur_shadow_tint: Tuple[float, float, float] = (0.28, 0.36, 0.33),
    band_px: int = 18,
    seed: int = 7,
) -> np.ndarray:
    """Pull 100% real photographed raised plush tufts from clean_bg over item's bottom edge."""
    if band_px <= 0:
        return canvas_rgb_f32
    h, w = item_mask_f32.shape
    mask_u8 = (item_mask_f32 > 0.5).astype(np.uint8)
    dist_from_out = cv2.distanceTransform(mask_u8, cv2.DIST_L2, 5).astype(np.float32)
    gy_m = cv2.Sobel(cv2.GaussianBlur(item_mask_f32, (0, 0), 8.0), cv2.CV_32F, 0, 1, ksize=3)
    bottom_face = np.clip((gy_m * -1.0 - 0.08) / 0.32, 0.0, 1.0)

    xx = np.arange(w, dtype=np.float32)[None, :]
    rng = np.random.default_rng(seed)
    p1, p2, p3 = rng.uniform(0.0, 6.28, size=3)
    wave = 0.62 + 0.24 * np.sin(xx * 0.017 + p1) + 0.14 * np.sin(xx * 0.043 + p2) + 0.10 * np.sin(xx * 0.091 + p3)
    local_band = np.clip(band_px * wave, 6.0, float(band_px) * 1.25)

    rim_proximity = np.clip(1.0 - dist_from_out / local_band, 0.0, 1.0)
    tuft_peaks = np.clip((relief - 0.48) / 0.30, 0.0, 1.0)
    base_lip = np.clip(1.0 - dist_from_out / 5.5, 0.0, 1.0) * 0.50

    wisp_a = np.maximum(rim_proximity * tuft_peaks, rim_proximity * base_lip) * bottom_face * item_mask_f32
    wisp_a = cv2.GaussianBlur(np.clip(wisp_a, 0.0, 0.96).astype(np.float32), (0, 0), sigmaX=0.6, sigmaY=0.6)
    wisp_a = wisp_a * item_mask_f32

    w_sh = shift_and_blur(wisp_a, dx=-1.0, dy=-3.5, sigma=3.5) * item_mask_f32
    canvas_rgb_f32 = apply_multiply_shadow(
        canvas_rgb_f32, w_sh, tint_factor=fur_shadow_tint, strength=0.28, relief=relief, valley_mod=False
    )

    wa3 = wisp_a[..., None]
    return canvas_rgb_f32 * (1.0 - wa3) + clean_bg_rgb_f32 * wa3


def apply_led_light_spill(
    canvas_rgb_f32: np.ndarray,
    item_mask_f32: np.ndarray,
    bulbs: Iterable[Tuple[float, float, float]],
    strength: float = 0.20,
    color_rgb: Tuple[float, float, float] = (255.0, 206.0, 124.0),
) -> np.ndarray:
    h, w, _ = canvas_rgb_f32.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    glow_field = np.zeros((h, w), dtype=np.float32)
    for bx, by, rad in bulbs:
        d2 = (xx - bx) ** 2 + (yy - by) ** 2
        glow_field = np.maximum(glow_field, np.exp(-d2 / (2.0 * (rad * 0.55) ** 2)))

    card_soft = cv2.GaussianBlur(item_mask_f32, (0, 0), sigmaX=4.0, sigmaY=4.0)
    spill_a = np.clip(glow_field * card_soft * strength, 0.0, strength + 0.04)[..., None]
    amber = np.array(color_rgb, dtype=np.float32)
    dst_n = np.clip(canvas_rgb_f32 / 255.0, 0.0, 1.0)
    src_n = (amber / 255.0)[None, None, :] * spill_a
    out_n = 1.0 - (1.0 - dst_n) * (1.0 - src_n)
    return out_n * 255.0


def _parse_xy(spec: str) -> Tuple[int, int]:
    parts = [p.strip() for p in spec.split(",")]
    if len(parts) != 2:
        raise ValueError(f"Expected X,Y coordinates, got: {spec!r}")
    return (int(round(float(parts[0]))), int(round(float(parts[1]))))


def _parse_box(spec: str) -> Tuple[int, int, int, int]:
    parts = [p.strip() for p in spec.split(",")]
    if len(parts) != 4:
        raise ValueError(f"Expected X0,Y0,X1,Y1 box, got: {spec!r}")
    x0, y0, x1, y1 = (int(round(float(p))) for p in parts)
    if x1 <= x0 or y1 <= y0:
        raise ValueError(f"Invalid box coordinates (must satisfy x1>x0, y1>y0): {spec!r}")
    return (x0, y0, x1, y1)


def _parse_bulb(spec: str) -> Tuple[float, float, float]:
    parts = [p.strip() for p in spec.split(",")]
    if len(parts) != 3:
        raise ValueError(f"Expected X,Y,RADIUS for --led-bulb, got: {spec!r}")
    return (float(parts[0]), float(parts[1]), float(parts[2]))


def _load_ui_font(size: int) -> ImageFont.ImageFont:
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


# ---------------------------------------------------------------------------
# Phase 2 Additions: Anchor Math, #808080 Hand Extractor & 2x Zoom QA Strip
# ---------------------------------------------------------------------------

def compute_anchor_width(product_cm: float, anchor_px: float, anchor_cm: float, scene_width: Optional[int] = None) -> int:
    """Compute target pixel width strictly from a real-world physical anchor."""
    if product_cm <= 0 or anchor_px <= 0 or anchor_cm <= 0:
        raise ValueError("product_cm, anchor_px, and anchor_cm must all be positive.")
    px_per_cm = float(anchor_px) / float(anchor_cm)
    target_w = max(1, int(round(float(product_cm) * px_per_cm)))
    pct_note = f" ({(100.0 * target_w / scene_width):.1f}% of scene width)" if scene_width else ""
    print(f"[ANCHOR] px/cm={px_per_cm:.2f} (anchor {anchor_px:.1f}px / {anchor_cm:.2f}cm) -> target_w={target_w}px{pct_note}")
    return target_w


def _catmull_rom_closed(points: np.ndarray, samples_per_seg: int = 6) -> np.ndarray:
    """Pure-NumPy closed centripetal-uniform Catmull-Rom spline smoother."""
    n = len(points)
    if n < 4:
        return points.astype(np.float32)
    out = []
    t = np.linspace(0.0, 1.0, samples_per_seg, endpoint=False, dtype=np.float32)[:, None]
    t2 = t * t
    t3 = t2 * t
    for i in range(n):
        p0 = points[(i - 1) % n]
        p1 = points[i]
        p2 = points[(i + 1) % n]
        p3 = points[(i + 2) % n]
        seg = 0.5 * (
            (2.0 * p1)
            + (-p0 + p2) * t
            + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
            + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
        )
        out.append(seg)
    return np.vstack(out).astype(np.float32)


def _fill_enclosed_holes(mask_u8: np.ndarray) -> np.ndarray:
    """Fill interior highlight/nail pinholes inside a binary 0/255 mask via cv2.floodFill."""
    h, w = mask_u8.shape
    padded = np.zeros((h + 2, w + 2), dtype=np.uint8)
    inv = cv2.bitwise_not(mask_u8)
    ff = inv.copy()
    # Flood exterior background starting from border pixels (top-left of padded canvas)
    cv2.floodFill(ff, padded, (0, 0), 0)
    # Any remaining 255 pixel inside `ff` is an enclosed hole -> fill it in mask
    holes = (ff == 255)
    # Restore wait: if (0,0) in inv was 0 (mask touched top-left corner), also scan all borders
    if inv[0, 0] == 0:
        ff2 = inv.copy()
        for x in range(w):
            if ff2[0, x] == 255:
                cv2.floodFill(ff2, np.zeros((h + 2, w + 2), dtype=np.uint8), (x, 0), 0)
            if ff2[h - 1, x] == 255:
                cv2.floodFill(ff2, np.zeros((h + 2, w + 2), dtype=np.uint8), (x, h - 1), 0)
        for y in range(h):
            if ff2[y, 0] == 255:
                cv2.floodFill(ff2, np.zeros((h + 2, w + 2), dtype=np.uint8), (0, y), 0)
            if ff2[y, w - 1] == 255:
                cv2.floodFill(ff2, np.zeros((h + 2, w + 2), dtype=np.uint8), (w - 1, y), 0)
        holes = (ff2 == 255)
    filled = mask_u8.copy()
    filled[holes] = 255
    return filled


def extract_hand_occlusion_from_gray_card(
    scene_rgb_u8: np.ndarray,
    gray_roi: Optional[Tuple[int, int, int, int]] = None,
    rb_thresh: float = 24.0,
    supersample: int = 4,
) -> Image.Image:
    """Extract clean RGBA foreground hand/finger occlusion over a matte #808080 blank card.

    Steps:
      1. Separate warm skin/nail pixels from matte neutral gray blank inside `gray_roi`
         using R-B delta + YCrCb chrominance while excluding neutral gray card pixels.
      2. Fill interior specular nail/skin highlight pinholes via `cv2.floodFill`.
      3. Smooth contour edges with 4x supersampled Catmull-Rom closed spline + subtle AA.
    """
    h, w, _ = scene_rgb_u8.shape
    if gray_roi is None:
        x0, y0, x1, y1 = 0, 0, w, h
    else:
        rx0, ry0, rx1, ry1 = gray_roi
        x0 = max(0, min(w - 1, rx0))
        y0 = max(0, min(h - 1, ry0))
        x1 = max(x0 + 1, min(w, rx1))
        y1 = max(y0 + 1, min(h, ry1))

    roi = scene_rgb_u8[y0:y1, x0:x1]
    roi_f = roi.astype(np.float32)
    r, g, b = roi_f[..., 0], roi_f[..., 1], roi_f[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    rb_delta = r - b
    ycrcb = cv2.cvtColor(roi, cv2.COLOR_RGB2YCrCb)
    cr = ycrcb[..., 1].astype(np.float32)
    cb = ycrcb[..., 2].astype(np.float32)

    is_neutral_gray = (np.abs(r - g) < 14.0) & (np.abs(g - b) < 14.0) & (lum >= 80.0) & (lum <= 185.0)
    skin_cond = ((rb_delta >= rb_thresh) | ((cr >= 136.0) & (cb <= 126.0))) & (~is_neutral_gray)
    raw_mask = (skin_cond.astype(np.uint8)) * 255

    # Clean tiny dust speckles while keeping thin finger tips intact
    kernel_sm = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    raw_mask = cv2.morphologyEx(raw_mask, cv2.MORPH_OPEN, kernel_sm, iterations=1)
    raw_mask = cv2.morphologyEx(raw_mask, cv2.MORPH_CLOSE, kernel_sm, iterations=1)
    filled = _fill_enclosed_holes(raw_mask)

    # Smooth contours with 4x supersampled Catmull-Rom closed spline
    rh, rw = filled.shape
    ss = max(1, int(supersample))
    ss_mask = np.zeros((rh * ss, rw * ss), dtype=np.uint8)
    contours, hierarchy = cv2.findContours(filled, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    if contours and hierarchy is not None:
        hier = hierarchy[0]
        # Draw outer contours first, then punch back any remaining non-hole interior cutouts
        for pass_hole in (False, True):
            for idx, cnt in enumerate(contours):
                is_hole = hier[idx][3] >= 0
                if is_hole != pass_hole:
                    continue
                if cv2.contourArea(cnt) < 12.0:
                    continue
                approx = cv2.approxPolyDP(cnt, epsilon=1.6, closed=True)
                pts = approx.reshape(-1, 2).astype(np.float32)
                if len(pts) >= 4:
                    smooth_pts = _catmull_rom_closed(pts, samples_per_seg=6)
                else:
                    smooth_pts = pts
                poly = np.round(smooth_pts * ss).astype(np.int32).reshape(-1, 1, 2)
                cv2.fillPoly(ss_mask, [poly], 0 if is_hole else 255)
        alpha_roi = cv2.resize(ss_mask, (rw, rh), interpolation=cv2.INTER_AREA)
    else:
        alpha_roi = filled

    alpha_roi = cv2.GaussianBlur(alpha_roi.astype(np.float32), (0, 0), sigmaX=0.8, sigmaY=0.8)
    alpha_roi_u8 = np.clip(alpha_roi, 0.0, 255.0).astype(np.uint8)

    full_rgba = np.zeros((h, w, 4), dtype=np.uint8)
    full_rgba[y0:y1, x0:x1, :3] = roi
    full_rgba[y0:y1, x0:x1, 3] = alpha_roi_u8
    return Image.fromarray(full_rgba, mode="RGBA")


def save_zoom_audit_strip(
    final_rgb_u8: np.ndarray,
    item_bboxes: Sequence[Tuple[str, Tuple[int, int, int, int]]],
    out_path: Path,
    zoom: float = 2.0,
    patch_radius: int = 80,
) -> Path:
    """Save a labeled 2x corner/contact zoom strip for 1-call read_file optical QA."""
    h, w, _ = final_rgb_u8.shape
    src_im = Image.fromarray(final_rgb_u8, mode="RGB")
    font = _load_ui_font(18)
    title_font = _load_ui_font(22)

    tile_src = patch_radius * 2
    tile_dst = max(64, int(round(tile_src * zoom)))
    pad = 16
    label_h = 30
    header_h = 46

    rows = max(1, len(item_bboxes))
    cols = 4
    canvas_w = pad + cols * (tile_dst + pad)
    canvas_h = header_h + rows * (tile_dst + label_h + pad) + pad
    strip = Image.new("RGB", (canvas_w, canvas_h), (24, 26, 30))
    dr = ImageDraw.Draw(strip)
    dr.text((pad, 11), f"OPTICAL MOCKUP {zoom:.1f}x CORNER & CONTACT AUDIT ({w}x{h}px)", font=title_font, fill=(240, 242, 246))

    for r_idx, (item_label, (x0, y0, x1, y1)) in enumerate(item_bboxes):
        corners = [
            ("TL", (x0, y0)),
            ("TR", (x1, y0)),
            ("BL", (x0, y1)),
            ("BR", (x1, y1)),
        ]
        row_y = header_h + r_idx * (tile_dst + label_h + pad)
        for c_idx, (tag, (cx, cy)) in enumerate(corners):
            lx0 = cx - patch_radius
            ly0 = cy - patch_radius
            lx1 = cx + patch_radius
            ly1 = cy + patch_radius
            # Pad with dark neutral if crop extends outside frame
            patch = Image.new("RGB", (tile_src, tile_src), (20, 20, 24))
            sx0, sy0 = max(0, lx0), max(0, ly0)
            sx1, sy1 = min(w, lx1), min(h, ly1)
            if sx1 > sx0 and sy1 > sy0:
                crop = src_im.crop((sx0, sy0, sx1, sy1))
                patch.paste(crop, (sx0 - lx0, sy0 - ly0))
            zoomed = patch.resize((tile_dst, tile_dst), Image.LANCZOS)
            tx = pad + c_idx * (tile_dst + pad)
            strip.paste(zoomed, (tx, row_y + label_h))
            dr.rectangle([tx - 1, row_y + label_h - 1, tx + tile_dst, row_y + label_h + tile_dst], outline=(90, 96, 108), width=1)
            dr.text((tx + 4, row_y + 5), f"{item_label} - {tag} ({cx},{cy})", font=font, fill=(220, 224, 232))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.suffix.lower() in (".jpg", ".jpeg"):
        strip.save(out_path, "JPEG", quality=92, subsampling=0, optimize=True)
    else:
        strip.save(out_path, "PNG", optimize=True)
    print(f"[QA] Saved {zoom:.1f}x zoom audit strip: {out_path} ({canvas_w}x{canvas_h})")
    return out_path


def _load_scene_config(cfg_path: Path) -> Dict[str, object]:
    """Load reusable scene_calibration.json and resolve relative asset paths."""
    data = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
    base_dir = cfg_path.resolve().parent
    for key in ("scene_image", "foreground_rgba"):
        val = data.get(key)
        if val:
            p = Path(str(val))
            data[key] = p if p.is_absolute() else (base_dir / p)
    return data


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Photorealistic Listing Mockup Compositor (Clean-Scene-First, Anchor Math, Multiply Shadows & Camera Optics)"
    )
    parser.add_argument("--scene-config", type=Path, help="Reusable scene_calibration.json config (loads scene, calibration, slots, fg, bulbs)")
    parser.add_argument("--scene", type=Path, help="Clean real photographed background plate (PNG/JPG)")
    parser.add_argument("--item", type=Path, action="append", help="Transparent RGBA print export PNG (repeatable for Front + Back)")
    parser.add_argument("--center", type=str, action="append", help="Item center X,Y on scene (repeatable, matches --item order)")
    parser.add_argument("--width", type=int, action="append", help="Target item pixel width on scene (repeatable; optional with Anchor Math or --scene-config)")
    parser.add_argument("--product-cm", type=float, help="Anchor Math: real physical product width in cm")
    parser.add_argument("--anchor-px", type=float, help="Anchor Math: measured pixel width/length of real reference anchor in scene")
    parser.add_argument("--anchor-cm", type=float, help="Anchor Math: real physical width/length of reference anchor in cm")
    parser.add_argument("--upscale-scene", type=float, default=None, help="Upscale background scene by factor via Lanczos BEFORE placing items (scales coords automatically)")
    parser.add_argument("--angle", type=float, action="append", help="Counter-clockwise rotation degrees (repeatable, default 0)")
    parser.add_argument("--tilt", choices=("none", "left", "right"), action="append", help="Subtle 3D keystone tilt side (repeatable)")
    parser.add_argument("--plush-wisps", type=int, default=None, help="Bottom real-plush tuck band in px (0 disables, 16-20 for plush fur)")
    parser.add_argument("--led-bulb", type=str, action="append", help="Warm LED spill bulb X,Y,RADIUS (repeatable)")
    parser.add_argument("--foreground-rgba", type=Path, help="Optional real foreground occlusion RGBA PNG (e.g. hand/wallet pocket)")
    parser.add_argument("--extract-hand-fg", type=Path, help="Extract RGBA hand occlusion from matte #808080 blank card scene and save to this path")
    parser.add_argument("--gray-roi", type=str, help="ROI box X0,Y0,X1,Y1 around matte #808080 blank card for --extract-hand-fg")
    parser.add_argument("--rb-thresh", type=float, default=24.0, help="R-B skin separation threshold for --extract-hand-fg (default: 24.0)")
    parser.add_argument("--neutral-bounce", action="store_true", default=None, help="Use luminance-only neutral edge bounce (prevents pink/warm tint on brushed silver or white cards near skin/wood)")
    parser.add_argument("--zoom-audit-out", type=Path, help="Optional output path for labeled 2x corner/contact zoom QA strip")
    parser.add_argument("--zoom-factor", type=float, default=2.0, help="Zoom factor for --zoom-audit-out (default: 2.0)")
    parser.add_argument("--out", type=Path, help="Output composite PNG or JPG path")
    parser.add_argument("--jpg-quality", type=int, default=93, help="JPEG quality when --out ends in .jpg/.jpeg")
    args = parser.parse_args()

    cfg: Dict[str, object] = _load_scene_config(args.scene_config) if args.scene_config else {}

    scene_path: Optional[Path] = args.scene or cfg.get("scene_image")  # type: ignore[assignment]
    if not scene_path:
        raise SystemExit("ERROR: Provide --scene or --scene-config containing 'scene_image'.")

    bg_im = Image.open(scene_path).convert("RGB")

    # Standalone or inline matte #808080 hand extraction (runs in native scene coordinates before upscale)
    extracted_fg_im: Optional[Image.Image] = None
    if args.extract_hand_fg:
        roi_box = _parse_box(args.gray_roi) if args.gray_roi else None
        if roi_box is None and args.center and args.width:
            cx0, cy0 = _parse_xy(args.center[0])
            tw0 = args.width[0]
            th0 = int(round(tw0 / 1.601))
            pad_x = int(round(tw0 * 0.12))
            pad_y = int(round(th0 * 0.18))
            roi_box = (cx0 - tw0 // 2 - pad_x, cy0 - th0 // 2 - pad_y, cx0 + tw0 // 2 + pad_x, cy0 + th0 // 2 + pad_y)
        extracted_fg_im = extract_hand_occlusion_from_gray_card(
            np.asarray(bg_im, dtype=np.uint8),
            gray_roi=roi_box,
            rb_thresh=args.rb_thresh,
        )
        args.extract_hand_fg.parent.mkdir(parents=True, exist_ok=True)
        extracted_fg_im.save(args.extract_hand_fg, "PNG", optimize=True)
        alpha_np = np.asarray(extracted_fg_im.split()[3], dtype=np.uint8)
        fg_pct = 100.0 * float((alpha_np > 128).sum()) / float(alpha_np.size)
        print(f"[HAND-FG] Extracted RGBA hand mask ({fg_pct:.2f}% opaque): {args.extract_hand_fg}")
        if not args.out:
            return 0

    if not args.out:
        raise SystemExit("ERROR: --out is required when compositing a mockup.")
    if not args.item:
        raise SystemExit("ERROR: At least one --item PNG is required.")

    upscale = args.upscale_scene if args.upscale_scene is not None else float(cfg.get("upscale_scene") or 1.0)
    if upscale > 1.0:
        new_w = max(1, int(round(bg_im.size[0] * upscale)))
        new_h = max(1, int(round(bg_im.size[1] * upscale)))
        print(f"[UPSCALE] Upscaling scene {bg_im.size[0]}x{bg_im.size[1]} -> {new_w}x{new_h} (factor={upscale:.2f}x Lanczos)")
        bg_im = bg_im.resize((new_w, new_h), Image.LANCZOS)

    cfg_slots = list(cfg.get("slots") or [])  # type: ignore[arg-type]
    n_items = len(args.item)

    centers: List[Tuple[int, int]] = []
    widths: List[int] = []
    angles: List[float] = []
    tilts: List[str] = []
    roles: List[str] = []

    anchor_args = (args.product_cm, args.anchor_px, args.anchor_cm)
    anchor_width_val: Optional[int] = None
    if all(v is not None for v in anchor_args):
        scaled_anchor_px = float(args.anchor_px) * (upscale if upscale > 1.0 else 1.0)  # type: ignore[arg-type]
        anchor_width_val = compute_anchor_width(
            float(args.product_cm),  # type: ignore[arg-type]
            scaled_anchor_px,
            float(args.anchor_cm),  # type: ignore[arg-type]
            scene_width=bg_im.size[0],
        )
    elif any(v is not None for v in anchor_args):
        raise SystemExit("ERROR: Provide all three Anchor Math flags together: --product-cm, --anchor-px, --anchor-cm.")

    for idx in range(n_items):
        slot = cfg_slots[idx] if idx < len(cfg_slots) else {}
        if args.center and idx < len(args.center):
            cx, cy = _parse_xy(args.center[idx])
        elif "center" in slot:
            cx, cy = int(round(float(slot["center"][0]))), int(round(float(slot["center"][1])))
        else:
            raise SystemExit(f"ERROR: Missing center coordinate for item #{idx + 1} (pass --center or slot in --scene-config).")

        if args.width and idx < len(args.width):
            tw = int(args.width[idx])
        elif anchor_width_val is not None:
            tw = anchor_width_val
            # Anchor width is already scaled by `upscale`
            scaled_cx = int(round(cx * upscale)) if upscale > 1.0 else cx
            scaled_cy = int(round(cy * upscale)) if upscale > 1.0 else cy
            centers.append((scaled_cx, scaled_cy))
            widths.append(tw)
            angles.append(args.angle[idx] if (args.angle and idx < len(args.angle)) else float(slot.get("angle", 0.0)))
            tilts.append(args.tilt[idx] if (args.tilt and idx < len(args.tilt)) else str(slot.get("tilt", "none")))
            roles.append(str(slot.get("role", f"item_{idx + 1}")))
            continue
        elif "width" in slot:
            tw = int(round(float(slot["width"])))
        else:
            raise SystemExit(f"ERROR: Missing width for item #{idx + 1} (pass --width, Anchor Math flags, or slot.width in --scene-config).")

        if upscale > 1.0:
            cx = int(round(cx * upscale))
            cy = int(round(cy * upscale))
            tw = max(1, int(round(tw * upscale)))

        centers.append((cx, cy))
        widths.append(tw)
        angles.append(args.angle[idx] if (args.angle and idx < len(args.angle)) else float(slot.get("angle", 0.0)))
        tilts.append(args.tilt[idx] if (args.tilt and idx < len(args.tilt)) else str(slot.get("tilt", "none")))
        roles.append(str(slot.get("role", f"item_{idx + 1}")))

    plush_wisps = args.plush_wisps if args.plush_wisps is not None else int(cfg.get("plush_wisps") or 0)
    if upscale > 1.0 and plush_wisps > 0:
        plush_wisps = max(1, int(round(plush_wisps * upscale)))

    neutral_bounce = args.neutral_bounce if args.neutral_bounce is not None else bool(cfg.get("neutral_bounce", False))

    clean_bg_f32 = np.asarray(bg_im, dtype=np.float32)
    canvas_f32 = clean_bg_f32.copy()
    h, w, _ = canvas_f32.shape
    bounce_rgb = tuple(float(x) for x in clean_bg_f32.mean(axis=(0, 1)))

    relief, disp_x, disp_y = compute_surface_relief(clean_bg_f32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    combined_mask = np.zeros((h, w), dtype=np.float32)
    item_bboxes: List[Tuple[str, Tuple[int, int, int, int]]] = []
    for idx in range(n_items):
        item_im = Image.open(args.item[idx]).convert("RGBA")
        ang = angles[idx]
        t_side = tilts[idx]
        cx, cy = centers[idx]
        tw = widths[idx]

        styled = apply_camera_optics(
            item_im,
            target_w=tw,
            tilt_side=t_side,
            bounce_rgb=bounce_rgb,
            seed=idx + 1,
            neutral_bounce=neutral_bounce,
        )
        canvas_f32, item_mask = place_item_with_multiply_shadows(
            canvas_f32,
            styled,
            center_xy=(cx, cy),
            angle_deg=ang,
            shadow_tiers=DEFAULT_PLUSH_SHADOW_TIERS,
            relief=relief,
            disp_x=disp_x,
            disp_y=disp_y,
            grid_x=xx,
            grid_y=yy,
        )
        if plush_wisps > 0:
            canvas_f32 = apply_plush_bottom_wisps(
                canvas_f32, clean_bg_f32, item_mask, relief, band_px=plush_wisps, seed=idx + 7
            )
        ys, xs = np.where(item_mask > 0.2)
        if xs.size > 0 and ys.size > 0:
            item_bboxes.append((roles[idx], (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))))
        combined_mask = np.maximum(combined_mask, item_mask)

    bulbs: List[Tuple[float, float, float]] = []
    if args.led_bulb:
        bulbs = [_parse_bulb(b) for b in args.led_bulb]
    elif cfg.get("led_bulbs"):
        for b in cfg["led_bulbs"]:  # type: ignore[index]
            bulbs.append((float(b[0]), float(b[1]), float(b[2])))
    if bulbs:
        if upscale > 1.0:
            bulbs = [(bx * upscale, by * upscale, br * upscale) for bx, by, br in bulbs]
        canvas_f32 = apply_led_light_spill(canvas_f32, combined_mask, bulbs=bulbs)

    fg_path: Optional[Path] = args.foreground_rgba or cfg.get("foreground_rgba")  # type: ignore[assignment]
    fg_im: Optional[Image.Image] = None
    if extracted_fg_im is not None:
        fg_im = extracted_fg_im
    elif fg_path:
        fg_im = Image.open(fg_path).convert("RGBA")
    if fg_im is not None:
        if fg_im.size != (w, h):
            fg_im = fg_im.resize((w, h), Image.LANCZOS)
        fg_arr = np.asarray(fg_im, dtype=np.float32)
        fg_a = (fg_arr[..., 3] / 255.0)[..., None]
        canvas_f32 = canvas_f32 * (1.0 - fg_a) + fg_arr[..., :3] * fg_a

    args.out.parent.mkdir(parents=True, exist_ok=True)
    final_u8 = np.clip(canvas_f32, 0.0, 255.0).astype(np.uint8)
    out_im = Image.fromarray(final_u8, mode="RGB")
    if args.out.suffix.lower() in (".jpg", ".jpeg"):
        out_im.save(args.out, "JPEG", quality=args.jpg_quality, subsampling=0, optimize=True)
    else:
        out_im.save(args.out, "PNG", optimize=True)
    print(f"[OK] Saved photorealistic mockup ({w}x{h}, neutral_bounce={neutral_bounce}): {args.out}")

    if args.zoom_audit_out and item_bboxes:
        save_zoom_audit_strip(final_u8, item_bboxes, args.zoom_audit_out, zoom=args.zoom_factor)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
