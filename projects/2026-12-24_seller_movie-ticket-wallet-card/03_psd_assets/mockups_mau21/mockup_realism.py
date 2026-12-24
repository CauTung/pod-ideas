#!/usr/bin/env python3
"""Shared photorealistic mockup compositing engine extracted from approved Pilot 02 v2.

Provides:
  - 100% photo-driven fur relief height map & strand displacement field (cv2.remap)
  - Multi-tier true Multiply physical shadows preserving real fur fibers underneath
  - Subtle 3D perspective keystone, directional flash lighting falloff, environment bounce,
    lifted photographic black floor / soft white roll-off, lens PSF blur, sensor grain,
    and 0.5 mm aluminum rim bevel
  - Real underlying plush bottom-edge wisps (100% photographed pixels from clean_bg,
    zero synthetic drawn fur) with soft Multiply fur-on-card shadow
  - Real adjacent LED warm golden-amber light spill (Screen blend)
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Tuple

import cv2
import numpy as np
from PIL import Image, ImageFilter


@dataclass(frozen=True)
class ShadowTier:
    dx: float
    dy: float
    sigma: float
    strength: float
    tint_factor: Tuple[float, float, float]
    warp_amount: float = 0.0
    valley_mod: bool = True


def compute_fur_relief(bg_rgb_f32: np.ndarray, disp_max: float = 6.5) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compute 100% photo-driven fur relief height map and strand displacement field."""
    lum = (0.299 * bg_rgb_f32[..., 0] + 0.587 * bg_rgb_f32[..., 1] + 0.114 * bg_rgb_f32[..., 2]) / 255.0
    l_low = cv2.GaussianBlur(lum, (0, 0), 22.0)
    l_mid = cv2.GaussianBlur(lum, (0, 0), 2.2)
    fur_relief = np.clip((l_mid - l_low) * 3.2 + 0.5, 0.0, 1.0).astype(np.float32)

    l_grad_src = cv2.GaussianBlur(lum, (0, 0), 4.0)
    gx = cv2.Sobel(l_grad_src, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(l_grad_src, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.hypot(gx, gy)
    scale = float(np.percentile(mag, 98.5)) + 1e-6
    disp_x = np.clip((gx / scale) * disp_max, -disp_max, disp_max).astype(np.float32)
    disp_y = np.clip((gy / scale) * disp_max, -disp_max, disp_max).astype(np.float32)
    return fur_relief, disp_x, disp_y


def shift_and_blur(mask: np.ndarray, dx: float, dy: float, sigma: float) -> np.ndarray:
    """Subpixel-accurate translate and Gaussian blur on a float32 [0..1] mask."""
    h, w = mask.shape
    mat = np.float32([[1.0, 0.0, dx], [0.0, 1.0, dy]])
    shifted = cv2.warpAffine(
        mask, mat, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0.0
    )
    if sigma > 0.0:
        shifted = cv2.GaussianBlur(shifted, (0, 0), sigmaX=sigma, sigmaY=sigma, borderType=cv2.BORDER_CONSTANT)
    return shifted


def warp_mask_by_fur(
    mask: np.ndarray,
    disp_x: np.ndarray,
    disp_y: np.ndarray,
    grid_x: np.ndarray,
    grid_y: np.ndarray,
    amount: float = 1.0,
) -> np.ndarray:
    """Organically break up shadow edges along photographed fur strands via cv2.remap."""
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
    fur_relief: np.ndarray,
    valley_mod: bool = True,
) -> np.ndarray:
    """True Multiply shadow preserving 100% of real fur fibers inside darkened regions."""
    tf = np.array(tint_factor, dtype=np.float32)
    mod = np.clip(1.22 - 0.44 * fur_relief, 0.65, 1.25) if valley_mod else 1.0
    s = np.clip(mask_f32 * strength * mod, 0.0, 0.96)[..., None]
    return canvas_rgb_f32 * (1.0 - s * (1.0 - tf[None, None, :]))


def apply_subtle_keystone(card_rgba: Image.Image, tilt_side: str, ratio: float = 0.015) -> Image.Image:
    """Apply subtle ~1.5% 3D perspective keystone so cards look tilted on uneven soft plush."""
    arr = np.asarray(card_rgba, dtype=np.uint8)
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
    elif tilt_side == "right":
        dst = np.float32([
            [inset_x, inset_y],
            [w - 1 - inset_x * 0.4, 0],
            [w - 1, h - 1 - inset_y * 0.4],
            [inset_x * 0.3, h - 1],
        ])
    else:
        return card_rgba
    mat = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(
        arr, mat, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)
    )
    return Image.fromarray(warped, mode="RGBA")


def apply_flash_metal_optics(
    card_rgba: Image.Image,
    target_w: int,
    tilt_side: str,
    bounce_rgb: Tuple[float, float, float],
    seed: int = 1,
    black_floor: Tuple[float, float, float] = (12.0, 12.0, 13.0),
    white_ceil: float = 246.0,
) -> Image.Image:
    """Photorealistic brushed aluminum & candid-flash camera match."""
    cw, ch = card_rgba.size
    target_h = int(round(ch * (target_w / cw)))
    card = card_rgba.resize((target_w, target_h), Image.LANCZOS).convert("RGBA")
    arr = np.asarray(card, dtype=np.float32)
    alpha = arr[..., 3] / 255.0

    yy, xx = np.mgrid[0:target_h, 0:target_w].astype(np.float32)
    u = xx / max(1.0, target_w - 1.0)
    v = yy / max(1.0, target_h - 1.0)
    rgb = arr[..., :3]

    # 1. Directional lighting falloff: upper-left brighter, bottom-right naturally dimmer
    diag = np.clip((u * 0.58 + v * 0.42), 0.0, 1.0)
    gain = 1.032 * (1.0 - diag) + 0.922 * diag
    bias = 7.5 * (1.0 - diag) - 5.5 * diag
    rgb = rgb * gain[..., None] + bias[..., None]

    # 2. Gentle brushed-metal glossy sheen
    hotspot = np.exp(-(((u - 0.27) / 0.42) ** 2 + ((v - 0.22) / 0.38) ** 2))
    ridge = np.exp(-(((u * 0.78 + v * 0.62) - 0.36) / 0.21) ** 2)
    glare = hotspot * 12.0 + ridge * 8.5
    rgb = rgb + glare[..., None]

    # 3. Distance-from-edge perimeter ambient bounce + outer 5 px subtle AO
    a_u8 = (alpha > 0.5).astype(np.uint8)
    dist = cv2.distanceTransform(a_u8, cv2.DIST_L2, 5).astype(np.float32)
    wrap_w = np.clip(1.0 - dist / 45.0, 0.0, 1.0)
    lum_card = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]) / 255.0
    bounce = np.array(bounce_rgb, dtype=np.float32)
    bounce_amt = (wrap_w * 0.046 * np.clip(lum_card * 1.15, 0.15, 1.0) + 0.015)[..., None]
    rgb = rgb * (1.0 - bounce_amt) + bounce[None, None, :] * bounce_amt

    br_edge = np.clip(1.0 - dist / 5.5, 0.0, 1.0) * np.clip((u * 0.55 + v * 0.45 - 0.30) / 0.70, 0.0, 1.0)
    rgb = rgb * (1.0 - br_edge[..., None] * 0.075)

    # 4. Matched photographic dynamic range
    bf = np.array(black_floor, dtype=np.float32)
    rgb = bf[None, None, :] + (np.clip(rgb, 0.0, 255.0) / 255.0) * (white_ceil - bf[None, None, :])

    # 5. Soft camera lens PSF match (0.45 px)
    rgb = cv2.GaussianBlur(rgb.astype(np.float32), (0, 0), sigmaX=0.45, sigmaY=0.45)

    # 6. 0.5 mm aluminum rim bevel
    a_img = card.split()[3]
    inner_a = np.asarray(a_img.filter(ImageFilter.MinFilter(3)), dtype=np.float32) / 255.0
    rim = np.clip(alpha - inner_a, 0.0, 1.0)
    tl_w = np.clip(1.0 - (u * 0.85 + v * 0.85), 0.0, 1.0)
    br_w = np.clip((u * 0.85 + v * 0.85) - 0.75, 0.0, 1.0)
    rgb = rgb + (rim * tl_w)[..., None] * 35.0
    rgb = rgb * (1.0 - (rim * br_w)[..., None] * 0.28)

    # 7. Matched fine phone camera sensor grain
    rng = np.random.default_rng(seed)
    grain = rng.normal(0.0, 2.0, size=(target_h, target_w, 1)).astype(np.float32)
    rgb = np.clip(rgb + grain * alpha[..., None], 0.0, 255.0)

    out = Image.fromarray(np.dstack([rgb, arr[..., 3]]).clip(0, 255).astype(np.uint8), mode="RGBA")
    return apply_subtle_keystone(out, tilt_side=tilt_side)


def place_card_with_multiply_shadows(
    canvas_rgb: np.ndarray,
    card_rgba: Image.Image,
    center_xy: Tuple[int, int],
    angle_deg: float,
    shadow_tiers: Iterable[ShadowTier],
    fur_relief: np.ndarray,
    disp_x: np.ndarray,
    disp_y: np.ndarray,
    grid_x: np.ndarray,
    grid_y: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray]:
    """Composite card onto canvas_rgb using multi-tier fur-textured Multiply shadows."""
    rotated = card_rgba.rotate(angle_deg, resample=Image.BICUBIC, expand=True)
    rw, rh = rotated.size
    px = center_xy[0] - rw // 2
    py = center_xy[1] - rh // 2

    rot_arr = np.asarray(rotated, dtype=np.float32)
    h, w, _ = canvas_rgb.shape
    card_rgb_full = np.zeros((h, w, 3), dtype=np.float32)
    card_a_full = np.zeros((h, w), dtype=np.float32)

    sx0 = max(0, -px)
    sy0 = max(0, -py)
    dx0 = max(0, px)
    dy0 = max(0, py)
    cw = min(rw - sx0, w - dx0)
    ch = min(rh - sy0, h - dy0)
    if cw > 0 and ch > 0:
        card_rgb_full[dy0 : dy0 + ch, dx0 : dx0 + cw] = rot_arr[sy0 : sy0 + ch, sx0 : sx0 + cw, :3]
        card_a_full[dy0 : dy0 + ch, dx0 : dx0 + cw] = rot_arr[sy0 : sy0 + ch, sx0 : sx0 + cw, 3] / 255.0

    for tier in shadow_tiers:
        m = shift_and_blur(card_a_full, dx=tier.dx, dy=tier.dy, sigma=tier.sigma)
        if tier.warp_amount > 0.0:
            m = warp_mask_by_fur(m, disp_x, disp_y, grid_x, grid_y, amount=tier.warp_amount)
        canvas_rgb = apply_multiply_shadow(
            canvas_rgb, m, tint_factor=tier.tint_factor, strength=tier.strength,
            fur_relief=fur_relief, valley_mod=tier.valley_mod,
        )

    a3 = card_a_full[..., None]
    canvas_rgb = canvas_rgb * (1.0 - a3) + card_rgb_full * a3
    return canvas_rgb, card_a_full


def apply_plush_bottom_wisps(
    canvas_rgb: np.ndarray,
    clean_bg_rgb: np.ndarray,
    card_mask: np.ndarray,
    fur_relief: np.ndarray,
    fur_shadow_tint: Tuple[float, float, float] = (0.28, 0.36, 0.33),
    band_px: int = 18,
    seed: int = 7,
) -> np.ndarray:
    """Pull 100% real photographed raised plush tufts from clean_bg over a card's bottom edge.

    Zero synthetic fur drawing: uses exact (x, y) underlying pixels from clean_bg gated by
    the photo's own high-frequency fur_relief peaks + gentle organic wave along bottom rim.
    """
    h, w = card_mask.shape
    mask_u8 = (card_mask > 0.5).astype(np.uint8)
    # Identify downward-facing outer bottom boundary: pixels inside card that are within
    # band_px above a non-card pixel directly below them.
    shifted_down = np.zeros_like(card_mask)
    if band_px > 0:
        # Distance only from outside below: compute vertical distance from bottom edge per column
        non_card_below = np.zeros_like(mask_u8)
        for dy in range(1, band_px + 1):
            outside = np.ones((h, w), dtype=np.uint8)
            outside[: h - dy, :] = (mask_u8[dy:, :] == 0).astype(np.uint8)
            # Only trigger near the card rim if outside is right below
            non_card_below = np.maximum(non_card_below, outside)

        # Compute exact pixel height above the bottom rim of each card column
        # Simple fast vectorized scan for bottom rim band using vertical distance transform
        dist_from_out = cv2.distanceTransform(mask_u8, cv2.DIST_L2, 5).astype(np.float32)
        # Keep only pixels that sit near a lower edge (gradient of card_mask pointing down/outward)
        gy_m = cv2.Sobel(cv2.GaussianBlur(card_mask, (0, 0), 8.0), cv2.CV_32F, 0, 1, ksize=3)
        bottom_face = np.clip((gy_m * -1.0 - 0.08) / 0.32, 0.0, 1.0)  # positive where card ends downward

        # Low-frequency natural wave so tuft reach varies organically across the bottom edge
        xx = np.arange(w, dtype=np.float32)[None, :]
        rng = np.random.default_rng(seed)
        p1, p2, p3 = rng.uniform(0.0, 6.28, size=3)
        wave = 0.62 + 0.24 * np.sin(xx * 0.017 + p1) + 0.14 * np.sin(xx * 0.043 + p2) + 0.10 * np.sin(xx * 0.091 + p3)
        local_band = np.clip(band_px * wave, 6.0, float(band_px) * 1.25)

        rim_proximity = np.clip(1.0 - dist_from_out / local_band, 0.0, 1.0)
        # Gate tightly to REAL raised tufts in the underlying photograph!
        tuft_peaks = np.clip((fur_relief - 0.48) / 0.30, 0.0, 1.0)
        # Lighter base lip so cream/white cards get airy plush tips without a muddy grey rim
        base_lip = np.clip(1.0 - dist_from_out / 5.5, 0.0, 1.0) * 0.50

        wisp_a = np.maximum(rim_proximity * tuft_peaks, rim_proximity * base_lip) * bottom_face * card_mask
        wisp_a = cv2.GaussianBlur(np.clip(wisp_a, 0.0, 0.96).astype(np.float32), (0, 0), sigmaX=0.6, sigmaY=0.6)
        wisp_a = wisp_a * card_mask

        # Cast subtle Multiply shadow right behind the raised plush edge onto the card
        w_sh = shift_and_blur(wisp_a, dx=-1.0, dy=-3.5, sigma=3.5) * card_mask
        canvas_rgb = apply_multiply_shadow(
            canvas_rgb, w_sh, tint_factor=fur_shadow_tint, strength=0.28, fur_relief=fur_relief, valley_mod=False
        )

        # Overlay real photographed plush pixels from clean_bg seamlessly
        wa3 = wisp_a[..., None]
        canvas_rgb = canvas_rgb * (1.0 - wa3) + clean_bg_rgb * wa3
    return canvas_rgb


def apply_led_light_spill(
    canvas_rgb: np.ndarray,
    card_mask: np.ndarray,
    bulbs: Iterable[Tuple[float, float, float]],
    strength: float = 0.20,
    color_rgb: Tuple[float, float, float] = (255.0, 206.0, 124.0),
) -> np.ndarray:
    """Soft warm golden-amber Screen glow from adjacent real LED bulbs onto card edges."""
    h, w, _ = canvas_rgb.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    glow_field = np.zeros((h, w), dtype=np.float32)
    for bx, by, rad in bulbs:
        d2 = (xx - bx) ** 2 + (yy - by) ** 2
        glow_field = np.maximum(glow_field, np.exp(-d2 / (2.0 * (rad * 0.55) ** 2)))

    card_soft = cv2.GaussianBlur(card_mask, (0, 0), sigmaX=4.0, sigmaY=4.0)
    spill_a = np.clip(glow_field * card_soft * strength, 0.0, strength + 0.04)[..., None]
    amber = np.array(color_rgb, dtype=np.float32)
    dst_n = np.clip(canvas_rgb / 255.0, 0.0, 1.0)
    src_n = (amber / 255.0)[None, None, :] * spill_a
    out_n = 1.0 - (1.0 - dst_n) * (1.0 - src_n)
    return out_n * 255.0
