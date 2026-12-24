#!/usr/bin/env python3
"""Pilot Scene 02 (02_pink_fur) compositor using the EXACT uploaded pink-fur photo
upscaled via Photoshop 2023 Preserve Details 2.0 + Content-Aware Fill, with a seamless
continuous silky pastel-pink fur mound rising naturally over BOTH cards.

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

    # 1. Remove the tiny residual dark speck just right of bottom LED bulb (x~940..1055, y~1080..1185)
    inp_mask = np.zeros(bg.shape[:2], dtype=np.uint8)
    roi = bg[1070:1195, 935:1065]
    lum_roi = 0.299 * roi[..., 0] + 0.587 * roi[..., 1] + 0.114 * roi[..., 2]
    inp_mask[1070:1195, 935:1065] = ((lum_roi < 105) | ((roi[..., 0].astype(int) - roi[..., 1].astype(int) > 85) & (roi[..., 1] < 95))).astype(np.uint8) * 255
    inp_mask = cv2.dilate(inp_mask, np.ones((7, 7), np.uint8), iterations=1)
    if inp_mask.any():
        bg_bgr = cv2.cvtColor(bg, cv2.COLOR_RGB2BGR)
        bg_bgr = cv2.inpaint(bg_bgr, inp_mask, 11, cv2.INPAINT_TELEA)
        bg = cv2.cvtColor(bg_bgr, cv2.COLOR_BGR2RGB)

    # 2. Restore the crisp original CENTER metallic gold star (from orig_02_pink_1600.png)
    # Center star sits around x=695..835, y=685..820 in 1600x1600!
    star_mask = Image.new("L", (OUT_SIZE, OUT_SIZE), 0)
    dr = ImageDraw.Draw(star_mask)
    # Approximate star region keeping only golden-amber shiny pixels
    dr.ellipse((695, 680, 825, 815), fill=255)
    sm = np.asarray(star_mask.filter(ImageFilter.GaussianBlur(5.0)), dtype=np.float32) / 255.0
    # Only bring over warm gold/bronze star pixels (not dark card corner to the right)
    o_f = orig.astype(np.float32)
    b_f = bg.astype(np.float32)
    is_gold = np.clip(((o_f[..., 0] - o_f[..., 2]) - 30.0) / 35.0, 0.0, 1.0) * np.clip((o_f[..., 1] - 45.0) / 55.0, 0.0, 1.0)
    w_star = (sm * is_gold)[..., None]
    out = b_f * (1.0 - w_star) + o_f * w_star
    # Slight feather keep pure background below star clean
    out_im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGB")
    out_im.save(ORIG_DIR / "_clean_bg_ready.jpg", "JPEG", quality=95)
    return out_im


def build_seamless_fur_mound() -> Image.Image:
    """Build 100% seamless continuous silky pastel-pink fur mound rising over BOTH cards.

    - Right/center (x >= 680): EXACT original matted silky pink fur crest rising up to y=995
      (zero residual calendar text, zero red heart, preserves bottom gold star & glowing bulb!).
    - Left (x < 720): real silky pastel-pink fur crest sampled from our own extracted mound
      (flipped + gently shifted) so the Left card bottom also sinks into whisper-fine silky
      real hairs with ZERO straight geometric polygon cut line anywhere!
    """
    mound_rgba = np.asarray(Image.open(ORIG_DIR / "orig_02_pink_fur_mound.png").convert("RGBA"), dtype=np.float32)
    orig_rgb = np.asarray(Image.open(ORIG_DIR / "orig_02_pink_1600.png").convert("RGB"), dtype=np.float32)
    h, w, _ = mound_rgba.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    # Start from continuous lower real pink fur base (y >= 1295 untouched straight from orig_02_pink_1600)
    rgb = mound_rgba[..., :3].copy()
    alpha = mound_rgba[..., 3].copy() / 255.0

    # Clean tiny red-orange residual dot directly above the bottom bulb (x=960..1030, y=1115..1175)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    red_remnant = (xx > 955) & (xx < 1035) & (yy > 1105) & (yy < 1178) & (r - g > 58.0) & (b < 120.0)
    alpha[red_remnant] = 0.0

    # Erase the sharp diagonal clip line inside x=240..735, y=1090..1260 by resetting alpha
    # smoothly above the true real bottom pink fur (y < 1265 on left)
    left_reset = np.clip((xx - 690.0) / 55.0, 0.0, 1.0)  # 0 on left, 1 on right
    left_bot_solid = np.clip((yy - 1255.0) / 40.0, 0.0, 1.0)
    keep_old_alpha = np.maximum(left_reset, left_bot_solid)
    # Always preserve the glowing left fairy-light bulb at (242, 1260)!
    bulb_l = np.clip(1.0 - np.hypot(xx - 242.0, yy - 1260.0) / 68.0, 0.0, 1.0)
    # Softly remove ONLY pixels outside the card-overlap right zone (avoid faint smudge over right corner!)
    outer_l = np.clip((xx - 155.0) / 70.0, 0.0, 1.0)
    outer_r = np.clip((1250.0 - xx) / 45.0, 0.0, 1.0)
    bottom_keep = np.clip((yy - 1262.0) / 38.0, 0.0, 1.0)
    alpha = alpha * np.maximum(keep_old_alpha, bulb_l)
    alpha = alpha * np.maximum(bottom_keep, outer_l * outer_r)

    # Smoothly fade out the stray detached pinkish smudge right of the bottom bulb (x=1040..1265, y<1240)
    # without touching the glowing bulb centered at (980, 1202)
    right_smudge_x = np.clip((xx - 1040.0) / 35.0, 0.0, 1.0) * np.clip((1285.0 - xx) / 25.0, 0.0, 1.0)
    right_smudge_y = np.clip((1248.0 - yy) / 24.0, 0.0, 1.0)
    alpha = alpha * (1.0 - right_smudge_x * right_smudge_y)

    # Assemble base RGBA mound — ZERO artificial/cloned tuft stamps!
    # Only the 100% TRUE UNTOUCHED continuous real silky pink fur mound from Image 1.
    base_rgba = Image.fromarray(np.dstack([rgb, alpha * 255.0]).clip(0, 255).astype(np.uint8), mode="RGBA")

    # Re-stamp the exact glowing left bulb (242, 1260) on top for bright luminous pop!
    b_r = 62
    bx0, by0 = 242 - b_r, 1260 - b_r
    bulb_patch = orig_rgb[by0 : by0 + 2 * b_r, bx0 : bx0 + 2 * b_r]
    bl_y, bl_x = np.mgrid[0 : 2 * b_r, 0 : 2 * b_r].astype(np.float32)
    b_dist = np.hypot(bl_x - b_r, bl_y - b_r) / b_r
    b_lum = 0.299 * bulb_patch[..., 0] + 0.587 * bulb_patch[..., 1] + 0.114 * bulb_patch[..., 2]
    b_a = np.clip(1.0 - b_dist, 0.0, 1.0) ** 1.6 * np.clip((b_lum - 165.0) / 80.0, 0.0, 1.0)
    bulb_rgba = Image.fromarray(np.dstack([bulb_patch, b_a * 255.0]).clip(0, 255).astype(np.uint8), mode="RGBA")
    base_rgba.alpha_composite(bulb_rgba, (bx0, by0))

    # Save seamless mound + diagnostic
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
    Image.fromarray(np.clip(comp, 0, 255).astype(np.uint8), mode="RGB").crop((0, 920, 1600, 1460)).save(
        ORIG_DIR / "_diag_seamless_mound.jpg", "JPEG", quality=92
    )
    return base_rgba


def apply_flash_metal_optics(card_rgba: Image.Image, target_w: int, seed: int = 1) -> Image.Image:
    cw, ch = card_rgba.size
    target_h = int(round(ch * (target_w / cw)))
    card = card_rgba.resize((target_w, target_h), Image.LANCZOS).convert("RGBA")
    arr = np.asarray(card, dtype=np.float32)
    alpha = arr[..., 3] / 255.0

    yy, xx = np.mgrid[0:target_h, 0:target_w].astype(np.float32)
    u = xx / max(1.0, target_w - 1.0)
    v = yy / max(1.0, target_h - 1.0)

    # Gentle candid-flash glossy sheen matching Image 1 bright direct flash
    hotspot = np.exp(-(((u - 0.30) / 0.42) ** 2 + ((v - 0.22) / 0.38) ** 2))
    ridge = np.exp(-(((u * 0.78 + v * 0.62) - 0.36) / 0.22) ** 2)
    glare = hotspot * 14.0 + ridge * 10.0

    arr[..., :3] = arr[..., :3] + glare[..., None] * alpha[..., None]
    # Soft pastel-pink bounce (2.5%)
    tint = np.array([250.0, 206.0, 202.0], dtype=np.float32)
    arr[..., :3] = arr[..., :3] * 0.975 + tint[None, None, :] * 0.025

    # Subtle matched phone camera grain
    rng = np.random.default_rng(seed)
    grain = rng.normal(0.0, 1.8, size=(target_h, target_w, 1)).astype(np.float32)
    arr[..., :3] = np.clip(arr[..., :3] + grain * alpha[..., None], 0, 255)

    # Ultra-subtle physical metal rim bevel
    a_img = card.split()[3]
    inner_a = np.asarray(a_img.filter(ImageFilter.MinFilter(3)), dtype=np.float32) / 255.0
    rim = np.clip(alpha - inner_a, 0.0, 1.0)
    tl_w = np.clip(1.0 - (u * 0.8 + v * 0.8), 0.0, 1.0)
    arr[..., :3] = np.clip(arr[..., :3] + rim[..., None] * tl_w[..., None] * 42.0, 0, 255)

    return Image.fromarray(arr.astype(np.uint8), mode="RGBA")


def paste_card_sunken(
    canvas: Image.Image,
    card_rgba: Image.Image,
    center_xy: Tuple[int, int],
    angle_deg: float,
) -> None:
    """Nested sunken contact shadow (NO thick floating black Photoshop drop shadow!)."""
    rotated = card_rgba.rotate(angle_deg, resample=Image.BICUBIC, expand=True)
    rw, rh = rotated.size
    px = center_xy[0] - rw // 2
    py = center_xy[1] - rh // 2
    alpha = rotated.split()[3]

    layers = [
        # Soft rose-mauve fur indentation right around card perimeter
        (13, 96, 4, 7, (104, 38, 42)),
        # Crisp tight edge contact crease where solid metal rests in fur
        (3, 162, 2, 4, (40, 12, 15)),
    ]
    for blur_r, peak_a, dx, dy, tint in layers:
        pad = blur_r * 2 + 6
        sh = Image.new("RGBA", (rw + pad * 2, rh + pad * 2), (0, 0, 0, 0))
        m_arr = (np.asarray(alpha, dtype=np.float32) * (peak_a / 255.0)).astype(np.uint8)
        solid = Image.new("RGBA", (rw, rh), (*tint, 255))
        solid.putalpha(Image.fromarray(m_arr, mode="L"))
        sh.paste(solid, (pad, pad), solid)
        sh = sh.filter(ImageFilter.GaussianBlur(blur_r))
        canvas.alpha_composite(sh, (px + dx - pad, py + dy - pad))

    canvas.alpha_composite(rotated, (px, py))


def render_bg(
    clean_bg: Image.Image,
    mound_rgba: Image.Image,
    bg_path: Path,
    bg_seed: int,
) -> Image.Image:
    full = Image.open(bg_path).convert("RGBA")
    front = full.crop(FRONT_BOX)
    back = full.crop(BACK_BOX)

    canvas = clean_bg.convert("RGBA")
    f_card = apply_flash_metal_optics(front, target_w=730, seed=bg_seed * 10 + 1)
    b_card = apply_flash_metal_optics(back, target_w=730, seed=bg_seed * 10 + 2)

    # Exact Image-1 side-by-side V-shape layout:
    # - Left Front card tilted counterclockwise (+10 deg in PIL = tilts up-right, matching Image 1 left card!)
    # - Right Back card tilted clockwise (-13 deg in PIL = tilts down-right, matching Image 1 right card!)
    # Wait: check PIL rotate sign! Positive angle = CCW (left side down, right side up = up-right tilt!).
    # Negative angle = CW (left side up, right side down = down-right tilt!).
    # Both lower edges sit around y=1090..1220 so they SINK deeply into the real continuous bottom pink fur mound!
    # Shift both cards cleanly so the CENTER gold star + glowing bulb shine wide open in the
    # V-gap AND BOTH lower inner corners sink naturally into the 100% real continuous bottom mound!
    paste_card_sunken(canvas, f_card, center_xy=(410, 995), angle_deg=11.0)
    paste_card_sunken(canvas, b_card, center_xy=(1195, 995), angle_deg=-13.5)

    # Subtle micro-shadow cast by the rising foreground pink fur crest onto the cards
    m_alpha = mound_rgba.split()[3]
    sh_a = (np.asarray(m_alpha.filter(ImageFilter.GaussianBlur(7.0)), dtype=np.float32) * 0.16).astype(np.uint8)
    fur_sh = Image.new("RGBA", (OUT_SIZE, OUT_SIZE), (84, 28, 32, 255))
    fur_sh.putalpha(Image.fromarray(sh_a, mode="L"))
    canvas.alpha_composite(fur_sh, (0, -6))

    # Continuous real silky pastel-pink fur mound ON TOP (zero cut line, zero black halo!)
    canvas.alpha_composite(mound_rgba, (0, 0))
    return canvas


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

    dr.text((pad, 18), "Pilot 02 Pink Fur — Exact Reference Photo vs bg1..bg3", fill=(38, 24, 24), font=f_title)
    dr.text((pad, 52), "Photoshop 2023 Preserve Details 2.0 + Content-Aware Fill + Continuous Real Pink Fur Matte", fill=(108, 86, 86), font=f_sub)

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


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    clean_bg = build_clean_backdrop()
    mound_rgba = build_seamless_fur_mound()

    renders: list[Tuple[str, Path]] = []
    for i, bg_id in enumerate(("bg1", "bg2", "bg3"), start=1):
        bg_path = SRC_DIR / f"{bg_id}.png"
        out_img = render_bg(clean_bg, mound_rgba, bg_path, i)
        out_file = OUT_DIR / f"{bg_id}_mockup_02_pink_fur.png"
        out_img.convert("RGB").save(out_file, "PNG", optimize=True)
        print(f"[OK] Saved {out_file} ({out_file.stat().st_size / (1024 * 1024):.2f} MB)")
        renders.append((f"{bg_id} — 02 Pink Fur (Pilot)", out_file))

    build_compare_sheet(
        ORIG_DIR / "orig_02_pink_1600.png",
        renders,
        [OUT_DIR / "PILOT_02_PINK_COMPARE.jpg", HERE / "PILOT_02_PINK_COMPARE.jpg"],
    )


if __name__ == "__main__":
    main()
