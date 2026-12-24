#!/usr/bin/env python3
"""Render the remaining 9 photorealistic 1600x1600 PNG mockups for Mẫu 21
using the approved Pilot 02 v2 Physical Multiply Fur-Shadow & Optics engine:
  - 01_sage_stars  (bg1..bg3)
  - 03_sage_cozy   (bg1..bg3)
  - 04_sage_wallet (bg1..bg3) — with REAL photographed blush-pink stitched leather wallet flap!

Leaves approved bg{1,2,3}_mockup_02_pink_fur.png untouched.
Generates per-scene 2x2 diagnostic comparisons + unified final 3x4 MOCKUP_SHOWCASE.jpg (12/12).
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from mockup_realism import (
    ShadowTier,
    apply_flash_metal_optics,
    apply_led_light_spill,
    apply_multiply_shadow,
    apply_plush_bottom_wisps,
    compute_fur_relief,
    place_card_with_multiply_shadows,
    shift_and_blur,
)

OUT_SIZE = 1600
FRONT_BOX = (11, 10, 1010, 634)
BACK_BOX = (11, 654, 1010, 1278)

SRC_DIR = Path(r"D:\Con Quạ\Mẫu 21")
OUT_DIR = SRC_DIR / "mockups"
HERE = Path(__file__).resolve().parent
ORIG_DIR = HERE / "scenes_orig"

# Sage plush shadow tiers (deep cool dusty-sage tones matching real sage fur valleys)
SAGE_TIERS = (
    ShadowTier(dx=5.0, dy=11.0, sigma=24.0, strength=0.48, tint_factor=(0.48, 0.56, 0.52), warp_amount=0.0, valley_mod=True),
    ShadowTier(dx=13.0, dy=17.0, sigma=10.0, strength=0.76, tint_factor=(0.24, 0.32, 0.29), warp_amount=1.0, valley_mod=True),
    ShadowTier(dx=2.0, dy=3.0, sigma=3.0, strength=0.80, tint_factor=(0.12, 0.18, 0.16), warp_amount=0.30, valley_mod=False),
)

SAGE_COZY_TIERS = (
    ShadowTier(dx=6.0, dy=12.0, sigma=26.0, strength=0.50, tint_factor=(0.45, 0.54, 0.50), warp_amount=0.0, valley_mod=True),
    ShadowTier(dx=14.0, dy=19.0, sigma=10.5, strength=0.78, tint_factor=(0.22, 0.30, 0.27), warp_amount=1.0, valley_mod=True),
    ShadowTier(dx=2.5, dy=3.5, sigma=3.2, strength=0.82, tint_factor=(0.11, 0.17, 0.15), warp_amount=0.30, valley_mod=False),
)


def load_crop_cards(bg_path: Path) -> Tuple[Image.Image, Image.Image]:
    full = Image.open(bg_path).convert("RGBA")
    return full.crop(FRONT_BOX), full.crop(BACK_BOX)


def polish_sage_01_bg() -> Image.Image:
    """Load spotless v4 Scene 01 sage backdrop (seamless real-photo pure fur)."""
    return Image.open(ORIG_DIR / "orig_01_sage_clean_bg_v4.png").convert("RGB")


def render_sage_scene(
    clean_bg_im: Image.Image,
    bg_path: Path,
    bg_seed: int,
    left_cfg: Tuple[int, Tuple[int, int], float],
    right_cfg: Tuple[int, Tuple[int, int], float],
    shadow_tiers: Iterable[ShadowTier],
    bounce_rgb: Tuple[float, float, float],
    bulbs: Iterable[Tuple[float, float, float]],
    wisp_band_px: int,
) -> Image.Image:
    front, back = load_crop_cards(bg_path)
    bg_rgb = np.asarray(clean_bg_im.convert("RGB"), dtype=np.float32)
    fur_relief, disp_x, disp_y = compute_fur_relief(bg_rgb)
    grid_y, grid_x = np.mgrid[0:OUT_SIZE, 0:OUT_SIZE].astype(np.float32)

    lw, l_xy, l_ang = left_cfg
    rw, r_xy, r_ang = right_cfg
    f_card = apply_flash_metal_optics(front, target_w=lw, tilt_side="left", bounce_rgb=bounce_rgb, seed=bg_seed * 10 + 1)
    b_card = apply_flash_metal_optics(back, target_w=rw, tilt_side="right", bounce_rgb=bounce_rgb, seed=bg_seed * 10 + 2)

    canvas = bg_rgb.copy()
    canvas, a_left = place_card_with_multiply_shadows(
        canvas, f_card, l_xy, l_ang, shadow_tiers, fur_relief, disp_x, disp_y, grid_x, grid_y
    )
    canvas, a_right = place_card_with_multiply_shadows(
        canvas, b_card, r_xy, r_ang, shadow_tiers, fur_relief, disp_x, disp_y, grid_x, grid_y
    )

    combined = np.maximum(a_left, a_right)
    # 100% real underlying sage plush tufts poking softly over bottom rims
    canvas = apply_plush_bottom_wisps(
        canvas, bg_rgb, combined, fur_relief, fur_shadow_tint=(0.24, 0.32, 0.29),
        band_px=wisp_band_px, seed=bg_seed * 13 + 5,
    )
    # Warm golden-amber fairy-light spill kissing adjacent card edges
    canvas = apply_led_light_spill(canvas, combined, bulbs=bulbs, strength=0.19)
    return Image.fromarray(np.clip(canvas, 0.0, 255.0).astype(np.uint8), mode="RGB")


def render_scene_04_wallet(
    clean_bg_im: Image.Image,
    wallet_flap_im: Image.Image,
    bg_path: Path,
    bg_seed: int,
) -> Image.Image:
    """Scene 04: Right Front card physically tucked inside real blush-pink leather pocket flap,
    Left Back card resting cleanly on lower-left sage plush with generous clearance.
    """
    front, back = load_crop_cards(bg_path)
    bg_rgb = np.asarray(clean_bg_im.convert("RGB"), dtype=np.float32)
    fur_relief, disp_x, disp_y = compute_fur_relief(bg_rgb)
    grid_y, grid_x = np.mgrid[0:OUT_SIZE, 0:OUT_SIZE].astype(np.float32)

    bounce_sage = (182.0, 198.0, 190.0)
    bounce_leather = (224.0, 192.0, 184.0)

    # Front card tucked parallel to measured pocket slit (-27.57 deg CW)
    f_card = apply_flash_metal_optics(front, target_w=710, tilt_side="right", bounce_rgb=bounce_leather, seed=bg_seed * 10 + 1)
    # Back card resting on lower-left sage plush
    b_card = apply_flash_metal_optics(back, target_w=665, tilt_side="left", bounce_rgb=bounce_sage, seed=bg_seed * 10 + 2)

    canvas = bg_rgb.copy()
    # Place Right Front card first (tucked snugly between clasp tab & lower stitched corner!)
    canvas, a_front = place_card_with_multiply_shadows(
        canvas, f_card, center_xy=(988, 782), angle_deg=-27.57,
        shadow_tiers=SAGE_TIERS, fur_relief=fur_relief, disp_x=disp_x, disp_y=disp_y, grid_x=grid_x, grid_y=grid_y,
    )
    # Place Left Back card cleanly below/left of Front card
    canvas, a_back = place_card_with_multiply_shadows(
        canvas, b_card, center_xy=(390, 1190), angle_deg=5.8,
        shadow_tiers=SAGE_TIERS, fur_relief=fur_relief, disp_x=disp_x, disp_y=disp_y, grid_x=grid_x, grid_y=grid_y,
    )

    # Measure & log exact pixel clearance between Front and Back cards
    dt_front = cv2.distanceTransform((a_front <= 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    min_gap = float(dt_front[a_back > 0.5].min())
    print(f"    [Scene 04] Front-to-Back clearance: {min_gap:.1f} px")

    # Subtle airy real sage plush bottom wisps ONLY on the lower-left Back card
    canvas = apply_plush_bottom_wisps(
        canvas, bg_rgb, a_back, fur_relief, fur_shadow_tint=(0.24, 0.32, 0.29),
        band_px=13, seed=bg_seed * 17 + 3,
    )

    # Cast realistic 2-tier Multiply pocket-lip shadow from the real leather wallet flap
    # STRICTLY onto the tucked Front card pixels!
    flap_arr = np.asarray(wallet_flap_im.convert("RGBA"), dtype=np.float32)
    flap_a = flap_arr[..., 3] / 255.0
    lip_soft = shift_and_blur(flap_a, dx=-7.0, dy=3.5, sigma=8.5) * a_front
    canvas = apply_multiply_shadow(
        canvas, lip_soft, tint_factor=(0.28, 0.19, 0.18), strength=0.58, fur_relief=fur_relief, valley_mod=False
    )
    lip_tight = shift_and_blur(flap_a, dx=-2.2, dy=1.2, sigma=2.2) * a_front
    canvas = apply_multiply_shadow(
        canvas, lip_tight, tint_factor=(0.18, 0.11, 0.10), strength=0.80, fur_relief=fur_relief, valley_mod=False
    )

    # Composite the 100% untouched photographed blush-pink stitched leather wallet flap ON TOP!
    fa3 = flap_a[..., None]
    canvas = canvas * (1.0 - fa3) + flap_arr[..., :3] * fa3

    # Subtle warm fairy-light spill from Scene 04's glowing bulbs
    bulbs_04 = [(175.0, 360.0, 72.0), (1175.0, 200.0, 78.0), (1455.0, 95.0, 72.0), (150.0, 1465.0, 78.0), (665.0, 1495.0, 75.0)]
    combined_exposed = np.maximum(a_front * (1.0 - flap_a), a_back)
    canvas = apply_led_light_spill(canvas, combined_exposed, bulbs=bulbs_04, strength=0.18)

    return Image.fromarray(np.clip(canvas, 0.0, 255.0).astype(np.uint8), mode="RGB")


def build_scene_compare(title: str, ref_path: Path, renders: list[Tuple[str, Path]], out_path: Path) -> None:
    cell = 620
    pad, gap, hdr_h, lbl_h = 26, 18, 70, 32
    W = pad * 2 + 2 * cell + gap
    H = pad + hdr_h + 2 * (lbl_h + cell) + gap + pad
    sheet = Image.new("RGB", (W, H), (242, 244, 243))
    dr = ImageDraw.Draw(sheet)
    try:
        f_title = ImageFont.truetype("georgiab.ttf", 26)
        f_lbl = ImageFont.truetype("consolab.ttf", 15)
    except Exception:
        f_title = f_lbl = ImageFont.load_default()
    dr.text((pad, 20), title, fill=(32, 42, 40), font=f_title)

    tiles = [("ANH GOC THAM KHAO", ref_path)] + renders
    for idx, (label, path) in enumerate(tiles):
        r_i, c_i = divmod(idx, 2)
        x0 = pad + c_i * (cell + gap)
        y0 = pad + hdr_h + r_i * (lbl_h + cell + gap)
        dr.text((x0, y0 + 6), label, fill=(38, 48, 46), font=f_lbl)
        im = Image.open(path).convert("RGB").resize((cell, cell), Image.LANCZOS)
        sheet.paste(im, (x0, y0 + lbl_h))
    sheet.save(out_path, "JPEG", quality=92, optimize=True)
    print(f"[DIAG] Saved {out_path.name}")


def build_master_showcase(out_paths: list[Path]) -> None:
    """Unified 3x4 showcase sheet of ALL 12/12 PNG mockups."""
    rows = [("bg1", "bg1 — Black/Silver (4-Photo)"), ("bg2", "bg2 — Burgundy/Cream (1-Photo B&W)"), ("bg3", "bg3 — Brown/Cream (1-Photo Gold)")]
    cols = [
        ("01_sage_stars", "01 Sage Stars"),
        ("02_pink_fur", "02 Pink Fur"),
        ("03_sage_cozy", "03 Sage Cozy"),
        ("04_sage_wallet", "04 Sage Wallet"),
    ]
    cell = 440
    pad, gap, hdr_h, col_lbl_h, row_lbl_w = 28, 16, 86, 30, 56
    W = pad * 2 + row_lbl_w + len(cols) * cell + (len(cols) - 1) * gap
    H = pad + hdr_h + col_lbl_h + len(rows) * cell + (len(rows) - 1) * gap + pad

    sheet = Image.new("RGB", (W, H), (244, 241, 238))
    dr = ImageDraw.Draw(sheet)
    try:
        f_title = ImageFont.truetype("georgiab.ttf", 32)
        f_sub = ImageFont.truetype("consola.ttf", 16)
        f_lbl = ImageFont.truetype("consolab.ttf", 16)
    except Exception:
        f_title = f_sub = f_lbl = ImageFont.load_default()

    dr.text((pad, 18), "Mau 21 — Full 12/12 Photorealistic Mockup Showcase (1600x1600 PNG)", fill=(36, 32, 30), font=f_title)
    dr.text(
        (pad, 58),
        "Photoshop 2023 Preserve Details 2.0 + Content-Aware Fill  |  Physical Multiply Shadows  |  Real Fur & Leather Wallet Flap",
        fill=(102, 92, 88),
        font=f_sub,
    )

    for ci, (_, c_title) in enumerate(cols):
        cx = pad + row_lbl_w + ci * (cell + gap)
        dr.text((cx + 8, pad + hdr_h + 4), c_title, fill=(42, 38, 36), font=f_lbl)

    for ri, (bg_id, _) in enumerate(rows):
        ry = pad + hdr_h + col_lbl_h + ri * (cell + gap)
        dr.text((pad + 6, ry + cell // 2 - 10), bg_id.upper(), fill=(48, 42, 40), font=f_lbl)
        for ci, (sc_id, _) in enumerate(cols):
            cx = pad + row_lbl_w + ci * (cell + gap)
            p = OUT_DIR / f"{bg_id}_mockup_{sc_id}.png"
            im = Image.open(p).convert("RGB").resize((cell, cell), Image.LANCZOS)
            sheet.paste(im, (cx, ry))

    for out_p in out_paths:
        sheet.save(out_p, "JPEG", quality=92, optimize=True)
        print(f"[SHOWCASE] Saved {out_p} ({out_p.stat().st_size / 1024:.1f} KB)")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    bg_01 = polish_sage_01_bg()
    bg_03 = Image.open(ORIG_DIR / "orig_03_sage_cozy_clean_bg_v4.png").convert("RGB")
    bg_04 = Image.open(ORIG_DIR / "orig_04_sage_wallet_clean_bg_v4.png").convert("RGB")
    flap_04 = Image.open(ORIG_DIR / "orig_04_wallet_flap.png").convert("RGBA")

    bulbs_01 = [(640.0, 390.0, 82.0), (912.0, 330.0, 82.0), (1280.0, 335.0, 78.0), (1380.0, 1185.0, 78.0), (380.0, 1480.0, 65.0)]
    bulbs_03 = [(575.0, 125.0, 82.0), (960.0, 245.0, 80.0), (1240.0, 285.0, 82.0), (25.0, 815.0, 68.0), (1555.0, 1265.0, 78.0)]

    r01: list[Tuple[str, Path]] = []
    r03: list[Tuple[str, Path]] = []
    r04: list[Tuple[str, Path]] = []

    for i, bg_id in enumerate(("bg1", "bg2", "bg3"), start=1):
        bg_path = SRC_DIR / f"{bg_id}.png"

        # Scene 01 — Sage Stars
        im01 = render_sage_scene(
            bg_01, bg_path, i,
            left_cfg=(725, (408, 825), 12.5),
            right_cfg=(725, (1192, 865), -14.0),
            shadow_tiers=SAGE_TIERS,
            bounce_rgb=(182.0, 198.0, 190.0),
            bulbs=bulbs_01,
            wisp_band_px=18,
        )
        p01 = OUT_DIR / f"{bg_id}_mockup_01_sage_stars.png"
        im01.save(p01, "PNG", optimize=True)
        print(f"[OK] {p01.name} ({p01.stat().st_size / (1024 * 1024):.2f} MB)")
        r01.append((f"{bg_id} — 01 Sage Stars", p01))

        # Scene 03 — Sage Cozy
        im03 = render_sage_scene(
            bg_03, bg_path, i + 10,
            left_cfg=(745, (412, 830), 9.5),
            right_cfg=(745, (1188, 855), -10.5),
            shadow_tiers=SAGE_COZY_TIERS,
            bounce_rgb=(184.0, 200.0, 194.0),
            bulbs=bulbs_03,
            wisp_band_px=22,
        )
        p03 = OUT_DIR / f"{bg_id}_mockup_03_sage_cozy.png"
        im03.save(p03, "PNG", optimize=True)
        print(f"[OK] {p03.name} ({p03.stat().st_size / (1024 * 1024):.2f} MB)")
        r03.append((f"{bg_id} — 03 Sage Cozy", p03))

        # Scene 04 — Sage Wallet (Real Leather Flap!)
        im04 = render_scene_04_wallet(bg_04, flap_04, bg_path, i + 20)
        p04 = OUT_DIR / f"{bg_id}_mockup_04_sage_wallet.png"
        im04.save(p04, "PNG", optimize=True)
        print(f"[OK] {p04.name} ({p04.stat().st_size / (1024 * 1024):.2f} MB)")
        r04.append((f"{bg_id} — 04 Sage Wallet", p04))

    build_scene_compare("Scene 01 — Sage Stars vs Ref 1", ORIG_DIR / "orig_01_sage_1600.png", r01, ORIG_DIR / "_diag_compare_01.jpg")
    build_scene_compare("Scene 03 — Sage Cozy vs Ref 3", ORIG_DIR / "orig_03_sage_cozy_1600.png", r03, ORIG_DIR / "_diag_compare_03.jpg")
    build_scene_compare("Scene 04 — Sage Wallet vs Ref 4", ORIG_DIR / "orig_04_sage_wallet_1600.png", r04, ORIG_DIR / "_diag_compare_04.jpg")

    build_master_showcase([OUT_DIR / "MOCKUP_SHOWCASE.jpg", HERE / "MOCKUP_SHOWCASE.jpg"])


if __name__ == "__main__":
    main()
