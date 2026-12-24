#!/usr/bin/env python3
"""Pilot Scene 02 (02_pink_fur) compositor using the EXACT uploaded pink-fur photo
upscaled via Photoshop 2023 Preserve Details 2.0 + Content-Aware Fill, upgraded with:
  - 100% photo-driven fur relief & strand displacement map (cv2.remap)
  - 3-tier true Multiply physical shadow stack (plush bed depression, directional
    fur-strand-warped cast shadow, razor-tight AO contact crease)
  - 2-tier Multiply foreground fur-on-card cast shadows (restricted to card mask)
  - Subtle 3D perspective keystone, directional flash falloff, brushed metal rim bevel,
    warm pink fur bounce, camera dynamic range/lens blur/grain match, LED light spill
  - Clean continuous silky pastel-pink fur mound with Bugs A, B, C eliminated

Outputs:
  - D:\\Con Quạ\\Mẫu 21\\mockups\\bg{1,2,3}_mockup_02_pink_fur.png (1600x1600 PNG)
  - PILOT_02_PINK_COMPARE.jpg (2x2 side-by-side vs exact Image 1 reference)
"""

from __future__ import annotations

from pathlib import Path
from typing import Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT_SIZE = 1600
FRONT_BOX = (11, 10, 1010, 634)
BACK_BOX = (11, 654, 1010, 1278)

SRC_DIR = Path(r"D:\Con Quạ\Mẫu 21")
OUT_DIR = SRC_DIR / "mockups"
HERE = Path(__file__).resolve().parent
ORIG_DIR = HERE / "scenes_orig"


def build_clean_backdrop() -> Image.Image:
    """Polish orig_02_pink_clean_bg_v2.png: inpaint tiny dark speck & restore center gold star."""
    bg = np.asarray(Image.open(ORIG_DIR / "orig_02_pink_clean_bg_v2.png").convert("RGB"), dtype=np.uint8)
    orig = np.asarray(Image.open(ORIG_DIR / "orig_02_pink_1600.png").convert("RGB"), dtype=np.uint8)

    # 1. Remove tiny residual dark speck just right of bottom LED bulb (x~940..1055, y~1080..1185)
    inp_mask = np.zeros(bg.shape[:2], dtype=np.uint8)
    roi = bg[1070:1195, 935:1065]
    lum_roi = 0.299 * roi[..., 0] + 0.587 * roi[..., 1] + 0.114 * roi[..., 2]
    inp_mask[1070:1195, 935:1065] = (
        (lum_roi < 105)
        | ((roi[..., 0].astype(int) - roi[..., 1].astype(int) > 85) & (roi[..., 1] < 95))
    ).astype(np.uint8) * 255
    inp_mask = cv2.dilate(inp_mask, np.ones((7, 7), np.uint8), iterations=1)
    if inp_mask.any():
        bg_bgr = cv2.cvtColor(bg, cv2.COLOR_RGB2BGR)
        bg_bgr = cv2.inpaint(bg_bgr, inp_mask, 11, cv2.INPAINT_TELEA)
        bg = cv2.cvtColor(bg_bgr, cv2.COLOR_BGR2RGB)

    # 2. Clean any faint straight dark/red remnant around x=1100..1260, y=1225..1285
    #    (only targets clearly anomalous dark/high-red pixels)
    inp_mask2 = np.zeros(bg.shape[:2], dtype=np.uint8)
    roi2 = bg[1225:1288, 1100:1265]
    lum2 = 0.299 * roi2[..., 0] + 0.587 * roi2[..., 1] + 0.114 * roi2[..., 2]
    red_ex2 = roi2[..., 0].astype(int) - roi2[..., 1].astype(int)
    inp_mask2[1225:1288, 1100:1265] = ((lum2 < 100) | ((red_ex2 > 95) & (roi2[..., 1] < 95))).astype(np.uint8) * 255
    if inp_mask2.any():
        inp_mask2 = cv2.dilate(inp_mask2, np.ones((5, 5), np.uint8), iterations=1)
        bg_bgr = cv2.cvtColor(bg, cv2.COLOR_RGB2BGR)
        bg_bgr = cv2.inpaint(bg_bgr, inp_mask2, 9, cv2.INPAINT_TELEA)
        bg = cv2.cvtColor(bg_bgr, cv2.COLOR_BGR2RGB)

    # 3. Restore the crisp original CENTER metallic gold star (from orig_02_pink_1600.png)
    #    Center star sits around x=695..825, y=680..815 in 1600x1600
    star_mask = Image.new("L", (OUT_SIZE, OUT_SIZE), 0)
    dr = ImageDraw.Draw(star_mask)
    dr.ellipse((695, 680, 825, 815), fill=255)
    sm = np.asarray(star_mask.filter(ImageFilter.GaussianBlur(5.0)), dtype=np.float32) / 255.0
    o_f = orig.astype(np.float32)
    b_f = bg.astype(np.float32)
    is_gold = np.clip(((o_f[..., 0] - o_f[..., 2]) - 30.0) / 35.0, 0.0, 1.0) * np.clip(
        (o_f[..., 1] - 45.0) / 55.0, 0.0, 1.0
    )
    w_star = (sm * is_gold)[..., None]
    out = b_f * (1.0 - w_star) + o_f * w_star
    out_im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGB")
    out_im.save(ORIG_DIR / "_clean_bg_ready.jpg", "JPEG", quality=95)
    return out_im


def build_seamless_fur_mound() -> Image.Image:
    """Build clean silky pastel-pink fur mound rising over BOTH cards' lower inner corners.

    Fixes Bugs A, B, C:
    - Keeps ONLY the genuine wispy silky pink fur crest in the center-bottom tuck zone
      (x ≈ 620..1075, y ≈ 995..1310) + glowing bulbs (242, 1260) and (980, 1202).
    - Pushes the solid continuous bottom floor strictly below y=1305 (smooth ramp 1305..1345)
      for x < 620 and x > 1075 so there is ZERO ghost halo under Left card (Bug A),
      ZERO red-pink strip below Right card (Bug B), and ZERO fade over Right card's
      bottom-right corner (Bug C).
    """
    mound_rgba = np.asarray(Image.open(ORIG_DIR / "orig_02_pink_fur_mound.png").convert("RGBA"), dtype=np.float32)
    orig_rgb = np.asarray(Image.open(ORIG_DIR / "orig_02_pink_1600.png").convert("RGB"), dtype=np.float32)
    h, w, _ = mound_rgba.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    rgb = mound_rgba[..., :3].copy()
    alpha = mound_rgba[..., 3].copy() / 255.0

    # Use ONLY the 100% genuine continuous wispy pink fur mound from orig_02_pink_1600.png
    # rising smoothly out of the rug onto BOTH cards (zero cut line along card edges!).
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    red_remnant = (xx > 955) & (xx < 1035) & (yy > 1105) & (yy < 1178) & (r - g > 58.0) & (b < 120.0)
    if red_remnant.any():
        red_f = cv2.dilate(red_remnant.astype(np.uint8), np.ones((5, 5), np.uint8), iterations=1).astype(np.float32)
        red_f = cv2.GaussianBlur(red_f, (0, 0), sigmaX=2.2, sigmaY=2.2)
        alpha = alpha * (1.0 - np.clip(red_f, 0.0, 1.0))

    # Build pure wispy pastel-pink fur mask inside the left side of the crest so zero
    # straight solid_poly line and zero red-blue pom-pom pixels ever appear!
    o_r, o_g, o_b = orig_rgb[..., 0], orig_rgb[..., 1], orig_rgb[..., 2]
    is_pastel_pink = (
        np.clip((o_r - 135.0) / 75.0, 0.0, 1.0)
        * np.clip((o_g - 95.0) / 55.0, 0.0, 1.0)
        * np.clip((o_b - 88.0) / 52.0, 0.0, 1.0)
        * np.clip((o_r - o_g - 14.0) / 28.0, 0.0, 1.0)
        * np.clip((o_r - o_b - 18.0) / 28.0, 0.0, 1.0)
    )
    # Guard against the red-blue cheerleader pom-pom ONLY above y=1185 (never carve holes in solid fur below!)
    y_pom_guard = np.clip((yy - (1150.0 + np.clip(735.0 - xx, 0.0, 140.0) * 0.45)) / 36.0, 0.0, 1.0)
    upper_left_only = np.clip((760.0 - xx) / 80.0, 0.0, 1.0) * np.clip((1185.0 - yy) / 28.0, 0.0, 1.0)
    alpha = alpha * (1.0 - upper_left_only) + np.minimum(alpha, is_pastel_pink * y_pom_guard) * upper_left_only

    # Softly remove stray detached smudge right of bottom bulb (x=1020..1090, y<1240)
    right_smudge = (
        np.clip((xx - 1020.0) / 32.0, 0.0, 1.0)
        * np.clip((1090.0 - xx) / 26.0, 0.0, 1.0)
        * np.clip((1242.0 - yy) / 28.0, 0.0, 1.0)
    )
    alpha = alpha * (1.0 - right_smudge)

    # Wide soft horizontal envelope strictly around the central rising fur crest
    env_x = np.clip((xx - 610.0) / 130.0, 0.0, 1.0) * np.clip((1115.0 - xx) / 115.0, 0.0, 1.0)
    env_y_bot = np.clip((1340.0 - yy) / 70.0, 0.0, 1.0)
    alpha = alpha * env_x * env_y_bot

    # Subtle micro-soften for seamless wispy tips
    alpha = cv2.GaussianBlur(alpha.astype(np.float32), (0, 0), sigmaX=0.65, sigmaY=0.65)

    # Decolor any faint dark fringe on left-crest semi-transparent hair tips
    left_tip = (xx < 765.0) & (alpha > 0.02) & (alpha < 0.85)
    f_ref_pink = np.array([234.0, 152.0, 145.0], dtype=np.float32)
    rgb[left_tip] = np.clip(np.maximum(rgb[left_tip], f_ref_pink * 0.88), 0.0, 255.0)

    base_rgba = Image.fromarray(np.dstack([rgb, alpha * 255.0]).clip(0, 255).astype(np.uint8), mode="RGBA")

    # Re-stamp BOTH exact glowing bulb cores (242, 1260) and (980, 1202) cleanly on top
    for bx_c, by_c, b_r, lum_lo in ((242, 1260, 56, 172.0), (980, 1202, 48, 184.0)):
        bx0, by0 = bx_c - b_r, by_c - b_r
        bulb_patch = orig_rgb[by0 : by0 + 2 * b_r, bx0 : bx0 + 2 * b_r]
        bl_y, bl_x = np.mgrid[0 : 2 * b_r, 0 : 2 * b_r].astype(np.float32)
        b_dist = np.hypot(bl_x - b_r, bl_y - b_r) / b_r
        b_lum = 0.299 * bulb_patch[..., 0] + 0.587 * bulb_patch[..., 1] + 0.114 * bulb_patch[..., 2]
        b_a = np.clip(1.0 - b_dist, 0.0, 1.0) ** 1.75 * np.clip((b_lum - lum_lo) / 70.0, 0.0, 1.0)
        bulb_rgba = Image.fromarray(np.dstack([bulb_patch, b_a * 255.0]).clip(0, 255).astype(np.uint8), mode="RGBA")
        base_rgba.alpha_composite(bulb_rgba, (bx0, by0))

    out_mound = ORIG_DIR / "orig_02_pink_fur_mound_seamless.png"
    base_rgba.save(out_mound, "PNG", optimize=True)
    print(f"[OK] Saved {out_mound}")

    # Split diagnostic preview
    m_np = np.asarray(base_rgba, dtype=np.float32)
    diag = np.zeros((h, w, 3), dtype=np.float32)
    diag[:, : w // 2] = 28.0
    diag[:, w // 2 :] = 250.0
    af = (m_np[..., 3] / 255.0)[..., None]
    comp = m_np[..., :3] * af + diag * (1.0 - af)
    Image.fromarray(np.clip(comp, 0, 255).astype(np.uint8), mode="RGB").crop((0, 920, 1600, 1480)).save(
        ORIG_DIR / "_diag_seamless_mound.jpg", "JPEG", quality=92
    )
    return base_rgba


def compute_fur_relief(bg_rgb_f32: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compute 100% photo-driven fur relief height map and strand displacement field."""
    lum = (0.299 * bg_rgb_f32[..., 0] + 0.587 * bg_rgb_f32[..., 1] + 0.114 * bg_rgb_f32[..., 2]) / 255.0
    l_low = cv2.GaussianBlur(lum, (0, 0), 22.0)
    l_mid = cv2.GaussianBlur(lum, (0, 0), 2.2)
    fur_relief = np.clip((l_mid - l_low) * 3.2 + 0.5, 0.0, 1.0).astype(np.float32)

    # Smooth gradient displacement normalized to [-6.5, +6.5] px so shadow edges break along fur locks
    l_grad_src = cv2.GaussianBlur(lum, (0, 0), 4.0)
    gx = cv2.Sobel(l_grad_src, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(l_grad_src, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.hypot(gx, gy)
    scale = float(np.percentile(mag, 98.5)) + 1e-6
    disp_x = np.clip((gx / scale) * 6.5, -6.5, 6.5).astype(np.float32)
    disp_y = np.clip((gy / scale) * 6.5, -6.5, 6.5).astype(np.float32)
    return fur_relief, disp_x, disp_y


def shift_and_blur(mask: np.ndarray, dx: float, dy: float, sigma: float) -> np.ndarray:
    """Subpixel-accurate translate and Gaussian blur on a float32 [0..1] mask."""
    h, w = mask.shape
    mat = np.float32([[1.0, 0.0, dx], [0.0, 1.0, dy]])
    shifted = cv2.warpAffine(mask, mat, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0.0)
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
    if valley_mod:
        mod = np.clip(1.22 - 0.44 * fur_relief, 0.65, 1.25)
    else:
        mod = 1.0
    s = np.clip(mask_f32 * strength * mod, 0.0, 0.96)[..., None]
    return canvas_rgb_f32 * (1.0 - s * (1.0 - tf[None, None, :]))


def apply_subtle_keystone(card_rgba: Image.Image, tilt_side: str) -> Image.Image:
    """Apply subtle ~1.5% 3D perspective keystone so cards look tilted on uneven soft fur."""
    arr = np.asarray(card_rgba, dtype=np.uint8)
    h, w = arr.shape[:2]
    inset_x = round(w * 0.015)  # ~11 px
    inset_y = round(h * 0.015)  # ~7 px
    src = np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]])
    if tilt_side == "left":
        # Left card slightly raised on upper-right edge facing center
        dst = np.float32([
            [inset_x * 0.4, 0],
            [w - 1 - inset_x, inset_y],
            [w - 1 - inset_x * 0.3, h - 1],
            [0, h - 1 - inset_y * 0.4],
        ])
    else:
        # Right card slightly raised on upper-left edge facing center
        dst = np.float32([
            [inset_x, inset_y],
            [w - 1 - inset_x * 0.4, 0],
            [w - 1, h - 1 - inset_y * 0.4],
            [inset_x * 0.3, h - 1],
        ])
    mat = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(arr, mat, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    return Image.fromarray(warped, mode="RGBA")


def apply_flash_metal_optics(card_rgba: Image.Image, target_w: int, tilt_side: str, seed: int = 1) -> Image.Image:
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

    # 1. Directional flash lighting falloff: upper-left brighter, bottom-right naturally dimmer
    diag = np.clip((u * 0.58 + v * 0.42), 0.0, 1.0)
    gain = 1.035 * (1.0 - diag) + 0.92 * diag
    bias = 8.0 * (1.0 - diag) - 6.0 * diag
    rgb = rgb * gain[..., None] + bias[..., None]

    # 2. Gentle diagonal glossy brushed-metal sheen matching candid direct flash
    hotspot = np.exp(-(((u - 0.26) / 0.40) ** 2 + ((v - 0.20) / 0.36) ** 2))
    ridge = np.exp(-(((u * 0.78 + v * 0.62) - 0.35) / 0.20) ** 2)
    glare = hotspot * 13.0 + ridge * 9.0
    rgb = rgb + glare[..., None]

    # 3. Distance-from-edge perimeter warm pink fur bounce (~45 px feather) + outer 5 px AO
    a_u8 = (alpha > 0.5).astype(np.uint8)
    dist = cv2.distanceTransform(a_u8, cv2.DIST_L2, 5).astype(np.float32)
    wrap_w = np.clip(1.0 - dist / 45.0, 0.0, 1.0)
    lum_card = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]) / 255.0
    pink_bounce = np.array([246.0, 174.0, 168.0], dtype=np.float32)
    bounce_amt = (wrap_w * 0.045 * np.clip(lum_card * 1.15, 0.15, 1.0) + 0.015)[..., None]
    rgb = rgb * (1.0 - bounce_amt) + pink_bounce[None, None, :] * bounce_amt

    # Subtle bottom-right edge darkening (~7% outer 5 px) so white card edges never glow digitally
    br_edge = np.clip(1.0 - dist / 5.5, 0.0, 1.0) * np.clip((u * 0.55 + v * 0.45 - 0.30) / 0.70, 0.0, 1.0)
    rgb = rgb * (1.0 - br_edge[..., None] * 0.075)

    # 4. Match photograph dynamic range: lift digital black floor (0 -> warm charcoal 13,9,10)
    #    and roll off pure digital white (255 -> 246)
    black_floor = np.array([13.0, 9.0, 10.0], dtype=np.float32)
    rgb = black_floor[None, None, :] + (rgb / 255.0) * (246.0 - black_floor[None, None, :])

    # 5. Subtle 0.45 px Gaussian camera lens PSF match (anti-razor-digital edges/text)
    rgb = cv2.GaussianBlur(rgb.astype(np.float32), (0, 0), sigmaX=0.45, sigmaY=0.45)

    # 6. Realistic 0.5 mm aluminum rim bevel (top-left specular + bottom-right shadowed edge)
    a_img = card.split()[3]
    inner_a = np.asarray(a_img.filter(ImageFilter.MinFilter(3)), dtype=np.float32) / 255.0
    rim = np.clip(alpha - inner_a, 0.0, 1.0)
    tl_w = np.clip(1.0 - (u * 0.85 + v * 0.85), 0.0, 1.0)
    br_w = np.clip((u * 0.85 + v * 0.85) - 0.75, 0.0, 1.0)
    rgb = rgb + (rim * tl_w)[..., None] * 36.0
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
    fur_relief: np.ndarray,
    disp_x: np.ndarray,
    disp_y: np.ndarray,
    grid_x: np.ndarray,
    grid_y: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray]:
    """Composite card onto canvas_rgb using a 3-tier fur-textured Multiply shadow stack.

    Returns (updated_canvas_rgb_f32, card_alpha_full_f32).
    """
    rotated = card_rgba.rotate(angle_deg, resample=Image.BICUBIC, expand=True)
    rw, rh = rotated.size
    px = center_xy[0] - rw // 2
    py = center_xy[1] - rh // 2

    rot_arr = np.asarray(rotated, dtype=np.float32)
    h, w, _ = canvas_rgb.shape
    card_rgb_full = np.zeros((h, w, 3), dtype=np.float32)
    card_a_full = np.zeros((h, w), dtype=np.float32)

    # Safe canvas-bounded blit coordinates
    sx0 = max(0, -px)
    sy0 = max(0, -py)
    dx0 = max(0, px)
    dy0 = max(0, py)
    cw = min(rw - sx0, w - dx0)
    ch = min(rh - sy0, h - dy0)
    if cw > 0 and ch > 0:
        card_rgb_full[dy0 : dy0 + ch, dx0 : dx0 + cw] = rot_arr[sy0 : sy0 + ch, sx0 : sx0 + cw, :3]
        card_a_full[dy0 : dy0 + ch, dx0 : dx0 + cw] = rot_arr[sy0 : sy0 + ch, sx0 : sx0 + cw, 3] / 255.0

    # Tier 1 — Wide plush bed indentation (all-around cushion depression)
    m1 = shift_and_blur(card_a_full, dx=6.0, dy=12.0, sigma=26.0)
    canvas_rgb = apply_multiply_shadow(
        canvas_rgb, m1, tint_factor=(0.52, 0.21, 0.24), strength=0.52, fur_relief=fur_relief, valley_mod=True
    )

    # Tier 2 — Directional cast shadow (upper-left flash -> lower-right shadow, fur-strand warped)
    m2 = shift_and_blur(card_a_full, dx=16.0, dy=20.0, sigma=10.5)
    m2 = warp_mask_by_fur(m2, disp_x, disp_y, grid_x, grid_y, amount=1.0)
    canvas_rgb = apply_multiply_shadow(
        canvas_rgb, m2, tint_factor=(0.30, 0.09, 0.12), strength=0.80, fur_relief=fur_relief, valley_mod=True
    )

    # Tier 3 — Softened deep contact crease (AO seam cradling metal into plush fur)
    m3 = shift_and_blur(card_a_full, dx=2.5, dy=3.5, sigma=3.2)
    m3 = warp_mask_by_fur(m3, disp_x, disp_y, grid_x, grid_y, amount=2.0 / 6.5)
    canvas_rgb = apply_multiply_shadow(
        canvas_rgb, m3, tint_factor=(0.18, 0.05, 0.07), strength=0.82, fur_relief=fur_relief, valley_mod=False
    )

    # Composite the card cleanly over the shadowed fur
    a3 = card_a_full[..., None]
    canvas_rgb = canvas_rgb * (1.0 - a3) + card_rgb_full * a3
    return canvas_rgb, card_a_full


def apply_led_light_spill(canvas_rgb: np.ndarray, card_mask: np.ndarray) -> np.ndarray:
    """Soft warm golden-amber Screen glow from adjacent real LED bulbs onto card edges."""
    h, w, _ = canvas_rgb.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    bulbs = [
        (836.0, 622.0, 72.0),
        (980.0, 1202.0, 68.0),
        (242.0, 1260.0, 64.0),
        (1438.0, 772.0, 62.0),
    ]
    glow_field = np.zeros((h, w), dtype=np.float32)
    for bx, by, rad in bulbs:
        d2 = (xx - bx) ** 2 + (yy - by) ** 2
        glow_field = np.maximum(glow_field, np.exp(-d2 / (2.0 * (rad * 0.55) ** 2)))

    # Restrict warm spill gently across the card surfaces (with slight soft halo past rim)
    card_soft = cv2.GaussianBlur(card_mask, (0, 0), sigmaX=4.0, sigmaY=4.0)
    spill_a = np.clip(glow_field * card_soft * 0.20, 0.0, 0.22)[..., None]
    amber = np.array([255.0, 206.0, 124.0], dtype=np.float32)
    # Screen blend: 1 - (1 - dst) * (1 - src * alpha)
    dst_n = np.clip(canvas_rgb / 255.0, 0.0, 1.0)
    src_n = (amber / 255.0)[None, None, :] * spill_a
    out_n = 1.0 - (1.0 - dst_n) * (1.0 - src_n)
    return out_n * 255.0


def render_bg(
    clean_bg: Image.Image,
    mound_rgba: Image.Image,
    bg_path: Path,
    bg_seed: int,
    fur_relief: np.ndarray,
    disp_x: np.ndarray,
    disp_y: np.ndarray,
    grid_x: np.ndarray,
    grid_y: np.ndarray,
) -> Image.Image:
    full = Image.open(bg_path).convert("RGBA")
    front = full.crop(FRONT_BOX)
    back = full.crop(BACK_BOX)

    canvas_rgb = np.asarray(clean_bg.convert("RGB"), dtype=np.float32).copy()
    f_card = apply_flash_metal_optics(front, target_w=730, tilt_side="left", seed=bg_seed * 10 + 1)
    b_card = apply_flash_metal_optics(back, target_w=730, tilt_side="right", seed=bg_seed * 10 + 2)

    # Balanced framing: slightly higher than y=995 so top empty space tightens,
    # keeping center gold star (760, 745) & glowing bulbs open and Right card
    # bottom-right corner safely above y=1285 (no Bug C corner fade).
    canvas_rgb, a_left = place_card_with_multiply_shadows(
        canvas_rgb, f_card, center_xy=(410, 962), angle_deg=11.0,
        fur_relief=fur_relief, disp_x=disp_x, disp_y=disp_y, grid_x=grid_x, grid_y=grid_y,
    )
    canvas_rgb, a_right = place_card_with_multiply_shadows(
        canvas_rgb, b_card, center_xy=(1190, 965), angle_deg=-13.5,
        fur_relief=fur_relief, disp_x=disp_x, disp_y=disp_y, grid_x=grid_x, grid_y=grid_y,
    )

    combined_card_mask = np.maximum(a_left, a_right)

    # 2-tier Multiply foreground fur-on-card cast shadows (STRICTLY restricted to card pixels!)
    mound_arr = np.asarray(mound_rgba, dtype=np.float32)
    mound_a_raw = mound_arr[..., 3] / 255.0

    # Keep 100% continuous wispy fur strands rising over BOTH cards and smoothly feathering
    # over ~60 px directly below the card edge into clean_bg (no sharp cutout, no shadow hole!).
    yy_c, xx_c = np.mgrid[0:OUT_SIZE, 0:OUT_SIZE].astype(np.float32)
    bulbs_keep = np.maximum(
        np.clip(1.0 - np.hypot(xx_c - 242.0, yy_c - 1260.0) / 56.0, 0.0, 1.0),
        np.clip(1.0 - np.hypot(xx_c - 980.0, yy_c - 1202.0) / 48.0, 0.0, 1.0),
    )
    card_below_zone = shift_and_blur(combined_card_mask, dx=0.0, dy=26.0, sigma=24.0)
    mound_blend = np.clip(card_below_zone * 1.35 + combined_card_mask, 0.0, 1.0)
    mound_a = mound_a_raw * np.maximum(mound_blend, bulbs_keep)

    # Soft clump shadow cast by rising fur wall onto card surface
    fs_soft = shift_and_blur(mound_a, dx=-4.0, dy=-11.0, sigma=12.0) * combined_card_mask
    canvas_rgb = apply_multiply_shadow(
        canvas_rgb, fs_soft, tint_factor=(0.56, 0.24, 0.27), strength=0.40, fur_relief=fur_relief, valley_mod=False
    )

    # Tight contact shadow right behind foreground silky hair tips
    fs_tight = shift_and_blur(mound_a, dx=-2.0, dy=-4.0, sigma=3.2) * combined_card_mask
    canvas_rgb = apply_multiply_shadow(
        canvas_rgb, fs_tight, tint_factor=(0.40, 0.14, 0.17), strength=0.52, fur_relief=fur_relief, valley_mod=False
    )

    # Composite continuous real silky pastel-pink fur mound rising smoothly from the rug ON TOP
    ma3 = mound_a[..., None]
    canvas_rgb = canvas_rgb * (1.0 - ma3) + mound_arr[..., :3] * ma3

    # Subtle real fairy-light warm amber spill kissing adjacent card edges
    canvas_rgb = apply_led_light_spill(canvas_rgb, combined_card_mask)

    return Image.fromarray(np.clip(canvas_rgb, 0.0, 255.0).astype(np.uint8), mode="RGB")


def build_compare_sheet(ref_path: Path, renders: list[Tuple[str, Path]], out_paths: list[Path]) -> None:
    cell = 640
    pad, gap, hdr_h, lbl_h = 28, 20, 74, 34
    W = pad * 2 + 2 * cell + gap
    H = pad + hdr_h + 2 * (lbl_h + cell) + gap + pad

    sheet = Image.new("RGB", (W, H), (246, 240, 238))
    dr = ImageDraw.Draw(sheet)
    try:
        f_title = ImageFont.truetype("georgiab.ttf", 28)
        f_sub = ImageFont.truetype("consola.ttf", 15)
        f_lbl = ImageFont.truetype("consolab.ttf", 16)
    except Exception:
        f_title = f_sub = f_lbl = ImageFont.load_default()

    dr.text((pad, 18), "Pilot 02 Pink Fur v2 — Physical Multiply Fur Shadows + Optics", fill=(38, 24, 24), font=f_title)
    dr.text(
        (pad, 52),
        "3-Tier Strand-Warped Multiply Shadow + 2-Tier Fur-on-Card Shadow + Keystone/Lens/LED Spill",
        fill=(108, 86, 86),
        font=f_sub,
    )

    tiles = [("ANH GOC MAU 2 (Tham khao)", ref_path)] + renders
    for idx, (label, path) in enumerate(tiles):
        r_i, c_i = divmod(idx, 2)
        x0 = pad + c_i * (cell + gap)
        y0 = pad + hdr_h + r_i * (lbl_h + cell + gap)
        dr.text((x0, y0 + 6), label, fill=(44, 28, 28), font=f_lbl)
        im = Image.open(path).convert("RGB").resize((cell, cell), Image.LANCZOS)
        sheet.paste(im, (x0, y0 + lbl_h))

    for p in out_paths:
        sheet.save(p, "JPEG", quality=92, optimize=True)
        print(f"[COMPARE] Saved {p} ({p.stat().st_size / 1024:.1f} KB)")


def build_zoom_diagnostic(bg1_path: Path, bg2_path: Path, out_path: Path) -> None:
    """Temporary 1:1 zoomed diagnostic strip for auditing shadows, fur overlap, and edges."""
    b1 = Image.open(bg1_path).convert("RGB")
    b2 = Image.open(bg2_path).convert("RGB")
    crops = [
        ("bg2 Right Card Cast Shadow (Top-Right / Bottom-Right)", b2.crop((1020, 620, 1600, 1300))),
        ("bg2 Center V-Gap + Fur Mound Overlap + Fur-on-Card Shadow", b2.crop((540, 820, 1140, 1340))),
        ("bg1 Left Card Cast Shadow (Bottom-Left / Top-Left)", b1.crop((0, 660, 560, 1320))),
    ]
    panel_h = 560
    pad, gap, lbl_h = 20, 18, 30
    resized = []
    total_w = pad * 2
    for label, im in crops:
        rw = int(round(im.width * (panel_h / im.height)))
        resized.append((label, im.resize((rw, panel_h), Image.LANCZOS)))
        total_w += rw + gap
    total_w -= gap
    sheet = Image.new("RGB", (total_w, pad * 2 + lbl_h + panel_h), (28, 24, 24))
    dr = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("consolab.ttf", 14)
    except Exception:
        font = ImageFont.load_default()
    x = pad
    for label, im in resized:
        dr.text((x, pad + 6), label, fill=(242, 224, 220), font=font)
        sheet.paste(im, (x, pad + lbl_h))
        x += im.width + gap
    sheet.save(out_path, "JPEG", quality=92, optimize=True)
    print(f"[DIAG] Saved {out_path}")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    clean_bg = build_clean_backdrop()
    mound_rgba = build_seamless_fur_mound()

    bg_f32 = np.asarray(clean_bg, dtype=np.float32)
    fur_relief, disp_x, disp_y = compute_fur_relief(bg_f32)
    grid_y, grid_x = np.mgrid[0:OUT_SIZE, 0:OUT_SIZE].astype(np.float32)

    renders: list[Tuple[str, Path]] = []
    for i, bg_id in enumerate(("bg1", "bg2", "bg3"), start=1):
        bg_path = SRC_DIR / f"{bg_id}.png"
        out_img = render_bg(
            clean_bg, mound_rgba, bg_path, i,
            fur_relief=fur_relief, disp_x=disp_x, disp_y=disp_y, grid_x=grid_x, grid_y=grid_y,
        )
        out_file = OUT_DIR / f"{bg_id}_mockup_02_pink_fur.png"
        out_img.save(out_file, "PNG", optimize=True)
        print(f"[OK] Saved {out_file} ({out_file.stat().st_size / (1024 * 1024):.2f} MB)")
        renders.append((f"{bg_id} — 02 Pink Fur v2", out_file))

    build_compare_sheet(
        ORIG_DIR / "orig_02_pink_1600.png",
        renders,
        [OUT_DIR / "PILOT_02_PINK_COMPARE.jpg", HERE / "PILOT_02_PINK_COMPARE.jpg"],
    )
    build_zoom_diagnostic(
        OUT_DIR / "bg1_mockup_02_pink_fur.png",
        OUT_DIR / "bg2_mockup_02_pink_fur.png",
        ORIG_DIR / "_diag_zoom_shadows.jpg",
    )


if __name__ == "__main__":
    main()
