#!/usr/bin/env python3
"""Prepare 300 DPI No-BG modular assets for Music Player 2-Sided Metal Wallet Card
matching approved Concept 01 (`concept_01_obsidian_player.jpg`) on Printway
`Template_3.35x2.1in_Wallet Insert Card_2 sides.tif` (1022 x 1288 px @ 300 DPI).

Generates:
  - sample_photos/couple_hero.png          (clean RGB portrait cropped from Concept 01)
  - assets/photo_mask.png                  (304x304 RGBA rounded square, r=24, 4x supersampled)
  - assets/soundwave_code_white.png        (1022x1288 RGBA, white badge w/ alpha-cutout headphones + 23 bars)
  - assets/soundwave_code_black.png        (1022x1288 RGBA, black badge w/ alpha-cutout headphones + 23 bars)
  - assets/player_controls_white.png       (1022x1288 RGBA, progress bar + prev/pause-ring/next)
  - assets/player_controls_black.png       (1022x1288 RGBA, progress bar + prev/pause-ring/next)

All file I/O strictly uses PIL.Image (Unicode-safe on Windows).
"""

from __future__ import annotations

from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
ASSETS = HERE / "assets"
SAMPLES = HERE / "sample_photos"
CONCEPT_01 = PROJ / "02_concepts" / "concept_01_obsidian_player.jpg"

CANVAS_W = 1022
CANVAS_H = 1288

# Exact Printway SAFE ZONEs: FRONT [43,42,979,602], BACK [43,686,979,1246]
PHOTO_BOX = (85, 88, 389, 392)   # 304 x 304 rounded square
PHOTO_R = 24

# Soundwave strip aligned below "Jake & Lily · Since 06/05/2020" in right column
WAVE_CENTER_Y = 323
BADGE_CX = 452
BADGE_R = 28

# Playback bar & controls matching Concept 01 layout
BAR_X0, BAR_X1 = 85, 937
BAR_Y = 440
BAR_H = 8
BAR_ACTIVE_FRAC = 0.62

CTRL_CX = 511
CTRL_CY = 524


def prepare_couple_photo() -> None:
    SAMPLES.mkdir(parents=True, exist_ok=True)
    im = Image.open(CONCEPT_01).convert("RGB")
    # Verified flat interior square bounds inside top dark card:
    # outer bright box: x=[327..686], y=[345..704] (359x359)
    # Using 4 px edge inset -> 351x351, clean rounded corner handled cleanly by alpha check / 10 px crop
    crop_box = (337, 355, 676, 694)  # 339x339 guaranteed zero dark metal corners
    crop = im.crop(crop_box)
    # Gentle sharpen for crisp 300 DPI metal print
    crop = crop.filter(ImageFilter.UnsharpMask(radius=1.0, percent=85, threshold=2))
    out = SAMPLES / "couple_hero.png"
    crop.save(out, "PNG")
    print(f"[PHOTO] Saved {out.name} ({crop.size[0]}x{crop.size[1]})")


def make_photo_mask() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    sc = 4
    w = PHOTO_BOX[2] - PHOTO_BOX[0]
    h = PHOTO_BOX[3] - PHOTO_BOX[1]
    alpha = Image.new("L", (w * sc, h * sc), 0)
    dr = ImageDraw.Draw(alpha)
    dr.rounded_rectangle([0, 0, w * sc - 1, h * sc - 1], radius=PHOTO_R * sc, fill=255)
    alpha_sm = alpha.resize((w, h), Image.LANCZOS)
    rgba = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    rgba.putalpha(alpha_sm)
    out = ASSETS / "photo_mask.png"
    rgba.save(out, "PNG")
    print(f"[MASK]  Saved {out.name} ({w}x{h}, r={PHOTO_R})")


def make_soundwave_code(name: str, ink_rgb: Tuple[int, int, int]) -> None:
    """Full-canvas 1022x1288 RGBA soundwave code strip with alpha-cutout headphones icon."""
    sc = 4
    cw, ch = CANVAS_W * sc, CANVAS_H * sc
    alpha = Image.new("L", (cw, ch), 0)
    dr = ImageDraw.Draw(alpha)

    bcx, bcy = BADGE_CX * sc, WAVE_CENTER_Y * sc
    br = BADGE_R * sc

    # 1. Solid circle badge
    dr.ellipse([bcx - br, bcy - br, bcx + br, bcy + br], fill=255)

    # 2. Punch out minimalist headphones silhouette to TRUE ALPHA = 0
    #    (NO Spotify 3-wave trademark logo!)
    arc_r = 14 * sc
    dr.arc(
        [bcx - arc_r, bcy - arc_r - 2 * sc, bcx + arc_r, bcy + arc_r - 2 * sc],
        start=180,
        end=0,
        fill=0,
        width=int(4.5 * sc),
    )
    # Left & right vertical headphone earcups
    dr.rounded_rectangle(
        [bcx - 16 * sc, bcy - 2 * sc, bcx - 8 * sc, bcy + 14 * sc],
        radius=3 * sc,
        fill=0,
    )
    dr.rounded_rectangle(
        [bcx + 8 * sc, bcy - 2 * sc, bcx + 16 * sc, bcy + 14 * sc],
        radius=3 * sc,
        fill=0,
    )

    # 3. 23 crisp rounded-cap vertical soundwave barcode bars
    bar_heights = [
        12, 24, 18, 38, 28, 50, 34, 20, 44, 58, 30, 16,
        42, 54, 26, 36, 18, 48, 32, 22, 40, 26, 12,
    ]
    start_x = 498
    pitch = 15.2
    bar_w = 7.0
    for i, bh in enumerate(bar_heights):
        x_center = (start_x + i * pitch) * sc
        half_w = (bar_w / 2.0) * sc
        half_h = (bh / 2.0) * sc
        dr.rounded_rectangle(
            [x_center - half_w, bcy - half_h, x_center + half_w, bcy + half_h],
            radius=half_w,
            fill=255,
        )

    alpha_sm = alpha.resize((CANVAS_W, CANVAS_H), Image.LANCZOS)
    rgba = Image.new("RGBA", (CANVAS_W, CANVAS_H), (ink_rgb[0], ink_rgb[1], ink_rgb[2], 0))
    rgba.putalpha(alpha_sm)
    out = ASSETS / f"soundwave_code_{name}.png"
    rgba.save(out, "PNG")
    print(f"[WAVE]  Saved {out.name} ({CANVAS_W}x{CANVAS_H})")


def make_player_controls(
    name: str,
    ink_rgb: Tuple[int, int, int],
    track_alpha: int,
) -> None:
    """Full-canvas 1022x1288 RGBA progress bar + 3 centered playback icons (prev, ring-pause, next)."""
    sc = 4
    cw, ch = CANVAS_W * sc, CANVAS_H * sc

    # Build RGB+A layer cleanly using separate alpha accumulation so inactive track opacity is exact
    base = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ov_track = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    dr_t = ImageDraw.Draw(ov_track)

    by = BAR_Y * sc
    bh_half = (BAR_H / 2.0) * sc
    x0, x1 = BAR_X0 * sc, BAR_X1 * sc
    x_active = int(x0 + (x1 - x0) * BAR_ACTIVE_FRAC)

    # Inactive track (full length)
    dr_t.rounded_rectangle(
        [x0, by - bh_half, x1, by + bh_half],
        radius=bh_half,
        fill=(ink_rgb[0], ink_rgb[1], ink_rgb[2], track_alpha),
    )

    ov_solid = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    dr_s = ImageDraw.Draw(ov_solid)
    solid = (ink_rgb[0], ink_rgb[1], ink_rgb[2], 255)

    # Active progress fill (62%)
    dr_s.rounded_rectangle(
        [x0, by - bh_half, x_active, by + bh_half],
        radius=bh_half,
        fill=solid,
    )

    # Center thin-ring Pause button (transparent interior, crisp outer ring + 2 vertical bars)
    cx, cy = CTRL_CX * sc, CTRL_CY * sc
    pr = 32 * sc
    ring_w = 4 * sc
    dr_s.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], outline=solid, width=ring_w)
    # 2 pause bars (6x24 px each, centered gap 8 px)
    pw_half = 3 * sc
    ph_half = 12 * sc
    p_off = 7 * sc
    dr_s.rounded_rectangle([cx - p_off - pw_half, cy - ph_half, cx - p_off + pw_half, cy + ph_half], radius=2 * sc, fill=solid)
    dr_s.rounded_rectangle([cx + p_off - pw_half, cy - ph_half, cx + p_off + pw_half, cy + ph_half], radius=2 * sc, fill=solid)

    # Previous track (|◁) at cx - 104
    px = (CTRL_CX - 104) * sc
    dr_s.rounded_rectangle([px - 14 * sc, cy - 13 * sc, px - 10 * sc, cy + 13 * sc], radius=1.5 * sc, fill=solid)
    dr_s.polygon([
        (px - 8 * sc, cy),
        (px + 12 * sc, cy - 13 * sc),
        (px + 12 * sc, cy + 13 * sc),
    ], fill=solid)

    # Next track (▷|) at cx + 104
    nx = (CTRL_CX + 104) * sc
    dr_s.polygon([
        (nx + 8 * sc, cy),
        (nx - 12 * sc, cy - 13 * sc),
        (nx - 12 * sc, cy + 13 * sc),
    ], fill=solid)
    dr_s.rounded_rectangle([nx + 10 * sc, cy - 13 * sc, nx + 14 * sc, cy + 13 * sc], radius=1.5 * sc, fill=solid)

    comp = Image.alpha_composite(base, ov_track)
    comp = Image.alpha_composite(comp, ov_solid)
    comp_sm = comp.resize((CANVAS_W, CANVAS_H), Image.LANCZOS)

    out = ASSETS / f"player_controls_{name}.png"
    comp_sm.save(out, "PNG")
    print(f"[CTRL]  Saved {out.name} ({CANVAS_W}x{CANVAS_H})")


def main() -> None:
    prepare_couple_photo()
    make_photo_mask()
    make_soundwave_code("white", (255, 255, 255))
    make_soundwave_code("black", (17, 18, 21))
    make_player_controls("white", (255, 255, 255), track_alpha=96)
    make_player_controls("black", (17, 18, 21), track_alpha=72)
    print("DONE preparing all No-BG modular assets.")


if __name__ == "__main__":
    main()
