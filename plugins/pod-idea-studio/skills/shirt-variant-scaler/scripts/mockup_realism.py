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
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional, Sequence, Tuple

import cv2
import numpy as np
from PIL import Image, ImageFilter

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


def _parse_bulb(spec: str) -> Tuple[float, float, float]:
    parts = [p.strip() for p in spec.split(",")]
    if len(parts) != 3:
        raise ValueError(f"Expected X,Y,RADIUS for --led-bulb, got: {spec!r}")
    return (float(parts[0]), float(parts[1]), float(parts[2]))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Photorealistic Listing Mockup Compositor (Photo-Driven Multiply Shadows & Camera Optics)"
    )
    parser.add_argument("--scene", type=Path, required=True, help="Clean real photographed background plate (PNG/JPG)")
    parser.add_argument("--item", type=Path, action="append", required=True, help="Transparent RGBA print export PNG (repeatable for Front + Back)")
    parser.add_argument("--center", type=str, action="append", required=True, help="Item center X,Y on scene (repeatable, matches --item order)")
    parser.add_argument("--width", type=int, action="append", required=True, help="Target item pixel width on scene (repeatable)")
    parser.add_argument("--angle", type=float, action="append", help="Counter-clockwise rotation degrees (repeatable, default 0)")
    parser.add_argument("--tilt", choices=("none", "left", "right"), action="append", help="Subtle 3D keystone tilt side (repeatable)")
    parser.add_argument("--plush-wisps", type=int, default=0, help="Bottom real-plush tuck band in px (0 disables, 16-20 for plush fur)")
    parser.add_argument("--led-bulb", type=str, action="append", help="Warm LED spill bulb X,Y,RADIUS (repeatable)")
    parser.add_argument("--foreground-rgba", type=Path, help="Optional real foreground occlusion RGBA PNG (e.g. leather wallet pocket)")
    parser.add_argument("--neutral-bounce", action="store_true", help="Use luminance-only neutral edge bounce (prevents pink/warm tint on brushed silver or white cards near skin/wood)")
    parser.add_argument("--out", type=Path, required=True, help="Output composite PNG or JPG path")
    parser.add_argument("--jpg-quality", type=int, default=93, help="JPEG quality when --out ends in .jpg/.jpeg")
    args = parser.parse_args()

    n_items = len(args.item)
    if len(args.center) != n_items or len(args.width) != n_items:
        raise SystemExit("ERROR: --item, --center, and --width must be provided the same number of times.")

    angles = args.angle or []
    tilts = args.tilt or []

    bg_im = Image.open(args.scene).convert("RGB")
    clean_bg_f32 = np.asarray(bg_im, dtype=np.float32)
    canvas_f32 = clean_bg_f32.copy()
    h, w, _ = canvas_f32.shape
    bounce_rgb = tuple(float(x) for x in clean_bg_f32.mean(axis=(0, 1)))

    relief, disp_x, disp_y = compute_surface_relief(clean_bg_f32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    combined_mask = np.zeros((h, w), dtype=np.float32)
    for idx in range(n_items):
        item_im = Image.open(args.item[idx]).convert("RGBA")
        ang = angles[idx] if idx < len(angles) else 0.0
        t_side = tilts[idx] if idx < len(tilts) else "none"
        cx, cy = _parse_xy(args.center[idx])
        tw = args.width[idx]

        styled = apply_camera_optics(
            item_im,
            target_w=tw,
            tilt_side=t_side,
            bounce_rgb=bounce_rgb,
            seed=idx + 1,
            neutral_bounce=args.neutral_bounce,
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
        if args.plush_wisps > 0:
            canvas_f32 = apply_plush_bottom_wisps(
                canvas_f32, clean_bg_f32, item_mask, relief, band_px=args.plush_wisps, seed=idx + 7
            )
        combined_mask = np.maximum(combined_mask, item_mask)

    if args.led_bulb:
        bulbs = [_parse_bulb(b) for b in args.led_bulb]
        canvas_f32 = apply_led_light_spill(canvas_f32, combined_mask, bulbs=bulbs)

    if args.foreground_rgba:
        fg_im = Image.open(args.foreground_rgba).convert("RGBA")
        if fg_im.size != (w, h):
            fg_im = fg_im.resize((w, h), Image.LANCZOS)
        fg_arr = np.asarray(fg_im, dtype=np.float32)
        fg_a = (fg_arr[..., 3] / 255.0)[..., None]
        canvas_f32 = canvas_f32 * (1.0 - fg_a) + fg_arr[..., :3] * fg_a

    args.out.parent.mkdir(parents=True, exist_ok=True)
    out_im = Image.fromarray(np.clip(canvas_f32, 0.0, 255.0).astype(np.uint8), mode="RGB")
    if args.out.suffix.lower() in (".jpg", ".jpeg"):
        out_im.save(args.out, "JPEG", quality=args.jpg_quality, subsampling=0, optimize=True)
    else:
        out_im.save(args.out, "PNG", optimize=True)
    print(f"[OK] Saved photorealistic mockup ({w}x{h}): {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
