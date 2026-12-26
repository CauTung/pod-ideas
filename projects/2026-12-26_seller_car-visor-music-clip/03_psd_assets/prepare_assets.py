#!/usr/bin/env python3
"""Prepare modular 300 DPI PNG assets & clean sample photos for Car_Visor_Music_Clip.psd
matching D:\\Con Quạ\\Template Mẫu.psd (1200 x 1200 px @ 300 DPI, SAFE ZONE 50..1149).

Generates:
  - assets/template_khung_guide.png  (exact Khung SAFE ZONE overlay from Template Mẫu.psd, read-only)
  - assets/plaque_mask.png           (1200x1200 rounded rect 860x1096 @ (170,52,1030,1148), r=38)
  - assets/bg_mask_1..8.png          (tight opaque rectangles for 8 B&W collage slots)
  - assets/hero_mask.png             (488x488 square mask for centered color hero portrait)
  - assets/hero_card_shadow.png      (1200x1200 soft grounded card shadow clipped to plaque_mask)
  - assets/player_dark_dock.png      (488x208 dark charcoal #141316 @ 82% opacity, bottom r=14)
  - assets/music_player_icons.png    (488x208 4x supersampled heart + track + 5 playback buttons)
  - assets/music_code_bar.png        (370x86 4x supersampled black pill + generic headphone + 23 bars)
  - sample_photos/hero_color.png & bg_01..08.png (clean crops from approved Concept 01)
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from psd_tools import PSDImage

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
ASSETS = HERE / "assets"
SAMPLES = HERE / "sample_photos"
VENDOR_PSD = Path(r"D:\Con Quạ\Template Mẫu.psd")
CONCEPT_01 = PROJ / "02_concepts" / "concept_01_clone_polish.png"

SIZE = 1200
PLAQUE_BOX = (170, 52, 1030, 1148)  # 860 x 1096, ratio 0.785, centered at (600,600)
PLAQUE_R = 38

HERO_BOX = (356, 252, 844, 740)     # 488 x 488 square
DOCK_BOX = (356, 740, 844, 948)     # 488 x 208
CODE_BOX = (415, 982, 785, 1068)    # 370 x 86

BG_SLOTS = {
    1: (170, 52, 456, 340),
    2: (456, 52, 744, 340),
    3: (744, 52, 1030, 340),
    4: (170, 340, 410, 792),
    5: (790, 340, 1030, 792),
    6: (170, 792, 456, 1148),
    7: (456, 792, 744, 1148),
    8: (744, 792, 1030, 1148),
}


def make_plaque_mask() -> Image.Image:
    sc = 4
    m = Image.new("L", (SIZE * sc, SIZE * sc), 0)
    dr = ImageDraw.Draw(m)
    x0, y0, x1, y1 = PLAQUE_BOX
    dr.rounded_rectangle([x0 * sc, y0 * sc, x1 * sc, y1 * sc], radius=PLAQUE_R * sc, fill=255)
    alpha = m.resize((SIZE, SIZE), Image.LANCZOS)
    rgba = Image.new("RGBA", (SIZE, SIZE), (255, 255, 255, 0))
    rgba.putalpha(alpha)
    rgba.save(ASSETS / "plaque_mask.png", "PNG")
    return alpha


def extract_vendor_guide() -> None:
    psd = PSDImage.open(VENDOR_PSD)
    found = False
    for lyr in psd.descendants():
        if lyr.name == "Khung" and lyr.kind == "pixel":
            im = lyr.composite(viewport=(0, 0, psd.width, psd.height))
            im.save(ASSETS / "template_khung_guide.png", "PNG")
            found = True
            break
    if not found:
        raise RuntimeError("Could not find 'Khung' guide layer in Template Mẫu.psd")


def make_slot_masks(plaque_alpha: Image.Image) -> None:
    for idx, (x0, y0, x1, y1) in BG_SLOTS.items():
        w, h = x1 - x0, y1 - y0
        m = Image.new("RGBA", (w, h), (255, 255, 255, 255))
        m.save(ASSETS / f"bg_mask_{idx}.png", "PNG")

    hw, hh = HERO_BOX[2] - HERO_BOX[0], HERO_BOX[3] - HERO_BOX[1]
    Image.new("RGBA", (hw, hh), (255, 255, 255, 255)).save(ASSETS / "hero_mask.png", "PNG")

    # Soft grounded shadow behind combined Hero + Dock card (clipped strictly inside plaque_mask!)
    sh_alpha = Image.new("L", (SIZE, SIZE), 0)
    dr = ImageDraw.Draw(sh_alpha)
    dr.rounded_rectangle(
        [HERO_BOX[0] + 2, HERO_BOX[1] + 10, DOCK_BOX[2] + 2, DOCK_BOX[3] + 12],
        radius=16, fill=145,
    )
    sh_alpha = sh_alpha.filter(ImageFilter.GaussianBlur(radius=18))
    # Clip strictly to plaque_alpha so 0 px leaks outside the acrylic cut-out
    sa = np.asarray(sh_alpha, dtype=np.float32) * (np.asarray(plaque_alpha, dtype=np.float32) / 255.0)
    sh_rgba = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    sh_rgba.putalpha(Image.fromarray(np.clip(sa, 0, 255).astype(np.uint8), mode="L"))
    sh_rgba.save(ASSETS / "hero_card_shadow.png", "PNG")


def make_player_dock() -> None:
    w, h = DOCK_BOX[2] - DOCK_BOX[0], DOCK_BOX[3] - DOCK_BOX[1]
    sc = 4
    im = Image.new("RGBA", (w * sc, h * sc), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    r = 14 * sc
    # Flat top edge seamlessly abutting hero photo; softly rounded bottom corners
    dr.rectangle([0, 0, w * sc, h * sc - r], fill=(20, 19, 22, 214))
    dr.rounded_rectangle([0, 0, w * sc, h * sc], radius=r, fill=(20, 19, 22, 214))
    # Subtle hairline top divider for clean editorial finish
    dr.rectangle([0, 0, w * sc, 2], fill=(255, 255, 255, 28))
    im.resize((w, h), Image.LANCZOS).save(ASSETS / "player_dark_dock.png", "PNG")


def draw_heart(dr: ImageDraw.ImageDraw, cx: float, cy: float, size: float, fill: Tuple[int, int, int, int]) -> None:
    pts = []
    for i in range(72):
        t = (i / 72.0) * 2.0 * math.pi
        hx = 16.0 * (math.sin(t) ** 3)
        hy = -(13.0 * math.cos(t) - 5.0 * math.cos(2 * t) - 2.0 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + hx * size / 32.0, cy + hy * size / 32.0))
    dr.polygon(pts, fill=fill)


def make_player_icons() -> None:
    w, h = DOCK_BOX[2] - DOCK_BOX[0], DOCK_BOX[3] - DOCK_BOX[1]
    sc = 4
    im = Image.new("RGBA", (w * sc, h * sc), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    white = (255, 255, 255, 255)
    track_dim = (170, 170, 178, 128)
    dark_cut = (20, 19, 22, 255)

    # 1. White solid heart right of title (local x ~ 444..468, y ~ 24..46)
    draw_heart(dr, 456 * sc, 36 * sc, 25 * sc, white)

    # 2. Progress bar (y = 108, x = 20..468, active up to ~19% matching 0:24 / 2:43)
    py = 108 * sc
    x_l, x_r = 20 * sc, 468 * sc
    x_dot = int(x_l + (x_r - x_l) * 0.148)
    dr.rounded_rectangle([x_l, py - 2 * sc, x_r, py + 2 * sc], radius=2 * sc, fill=track_dim)
    dr.rounded_rectangle([x_l, py - 2 * sc, x_dot, py + 2 * sc], radius=2 * sc, fill=white)
    dr.ellipse([x_dot - 6 * sc, py - 6 * sc, x_dot + 6 * sc, py + 6 * sc], fill=white)

    # 3. 5 Centered playback icons (local y = 164)
    cy = 164 * sc
    cx = (w // 2) * sc  # 244 * sc

    # Center Play Button (solid white circle d=46, dark triangle play cutout)
    pr = 23 * sc
    dr.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], fill=white)
    dr.polygon([
        (cx - 5 * sc, cy - 10 * sc),
        (cx - 5 * sc, cy + 10 * sc),
        (cx + 11 * sc, cy),
    ], fill=dark_cut)

    # Previous (left -60 px)
    px = cx - 58 * sc
    dr.rectangle([px - 10 * sc, cy - 10 * sc, px - 6 * sc, cy + 10 * sc], fill=white)
    dr.polygon([(px - 5 * sc, cy), (px + 10 * sc, cy - 10 * sc), (px + 10 * sc, cy + 10 * sc)], fill=white)

    # Next (right +60 px)
    nx = cx + 58 * sc
    dr.rectangle([nx + 6 * sc, cy - 10 * sc, nx + 10 * sc, cy + 10 * sc], fill=white)
    dr.polygon([(nx + 5 * sc, cy), (nx - 10 * sc, cy - 10 * sc), (nx - 10 * sc, cy + 10 * sc)], fill=white)

    # Shuffle (left -114 px) — subtle clean crossing arrows
    sx = cx - 114 * sc
    sw = int(2.6 * sc)
    dim_w = (232, 232, 238, 225)
    dr.line([(sx - 10 * sc, cy + 7 * sc), (sx - 3 * sc, cy + 7 * sc), (sx + 4 * sc, cy - 7 * sc), (sx + 10 * sc, cy - 7 * sc)], fill=dim_w, width=sw)
    dr.line([(sx - 10 * sc, cy - 7 * sc), (sx - 3 * sc, cy - 7 * sc), (sx + 4 * sc, cy + 7 * sc), (sx + 10 * sc, cy + 7 * sc)], fill=dim_w, width=sw)
    dr.polygon([(sx + 12 * sc, cy - 7 * sc), (sx + 7 * sc, cy - 11 * sc), (sx + 7 * sc, cy - 3 * sc)], fill=dim_w)
    dr.polygon([(sx + 12 * sc, cy + 7 * sc), (sx + 7 * sc, cy + 3 * sc), (sx + 7 * sc, cy + 11 * sc)], fill=dim_w)

    # Repeat (right +114 px) — clean rounded loop with arrow
    rx = cx + 114 * sc
    dr.rounded_rectangle([rx - 10 * sc, cy - 7 * sc, rx + 10 * sc, cy + 7 * sc], radius=4 * sc, outline=dim_w, width=sw)
    # Break right-top and left-bottom gaps slightly and place arrowheads
    dr.rectangle([rx + 4 * sc, cy - 11 * sc, rx + 12 * sc, cy - 3 * sc], fill=(20, 19, 22, 0))
    dr.polygon([(rx + 8 * sc, cy - 7 * sc), (rx + 2 * sc, cy - 11 * sc), (rx + 2 * sc, cy - 3 * sc)], fill=dim_w)
    dr.rectangle([rx - 12 * sc, cy + 3 * sc, rx - 4 * sc, cy + 11 * sc], fill=(20, 19, 22, 0))
    dr.polygon([(rx - 8 * sc, cy + 7 * sc), (rx - 2 * sc, cy + 3 * sc), (rx - 2 * sc, cy + 11 * sc)], fill=dim_w)

    # Save on full 1200x1200 transparent canvas so Photoshop placePngExact keeps 0.00 px alignment
    icons_488 = im.resize((w, h), Image.LANCZOS)
    full = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    full.paste(icons_488, (DOCK_BOX[0], DOCK_BOX[1]))
    full.save(ASSETS / "music_player_icons.png", "PNG")


def make_code_bar() -> None:
    w, h = CODE_BOX[2] - CODE_BOX[0], CODE_BOX[3] - CODE_BOX[1]
    sc = 4
    im = Image.new("RGBA", (w * sc, h * sc), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)

    # Solid black rounded pill (#0B0B0D)
    dr.rounded_rectangle([0, 0, w * sc, h * sc], radius=14 * sc, fill=(11, 11, 13, 255))

    # Left generic headphone circle badge (NO Spotify 3-wave logo!)
    bcx, bcy = 48 * sc, (h // 2) * sc
    br = 25 * sc
    dr.ellipse([bcx - br, bcy - br, bcx + br, bcy + br], fill=(255, 255, 255, 255))
    blk = (11, 11, 13, 255)
    # Headband arc
    arc_r = 13 * sc
    dr.arc([bcx - arc_r, bcy - arc_r - 1 * sc, bcx + arc_r, bcy + arc_r + 1 * sc], start=180, end=0, fill=blk, width=int(4.2 * sc))
    # Left & right earcups
    dr.rounded_rectangle([bcx - 15 * sc, bcy - 1 * sc, bcx - 7 * sc, bcy + 13 * sc], radius=3 * sc, fill=blk)
    dr.rounded_rectangle([bcx + 7 * sc, bcy - 1 * sc, bcx + 15 * sc, bcy + 13 * sc], radius=3 * sc, fill=blk)

    # 23 crisp symmetrical white rounded vertical soundwave barcode bars
    heights = [
        10, 20, 32, 16, 40, 28, 48, 34, 22, 44, 30, 52,
        24, 38, 18, 46, 30, 42, 22, 34, 20, 28, 12,
    ]
    start_x = 96 * sc
    bar_w = 5.2 * sc
    gap = 10.6 * sc
    for i, bh in enumerate(heights):
        bx0 = start_x + i * gap
        bx1 = bx0 + bar_w
        by0 = bcy - (bh * sc) / 2.0
        by1 = bcy + (bh * sc) / 2.0
        dr.rounded_rectangle([bx0, by0, bx1, by1], radius=bar_w / 2.0, fill=(255, 255, 255, 255))

    im.resize((w, h), Image.LANCZOS).save(ASSETS / "music_code_bar.png", "PNG")


def crop_sample_photos() -> None:
    src = Image.open(CONCEPT_01).convert("RGB")
    # Carefully verified zero-UI, zero-bevel, zero-hero-corner crops from approved Concept 01 (864x1080)
    crops = {
        "hero_color": (282, 286, 616, 682),
        "bg_01": (122, 166, 279, 405),
        "bg_02": (332, 166, 540, 270),
        "bg_03": (548, 174, 748, 282),
        "bg_04": (122, 428, 266, 694),
        "bg_05": (632, 376, 752, 684),
        "bg_06": (124, 716, 266, 962),
        "bg_08": (592, 796, 752, 956),
    }
    for name, box in crops.items():
        c = src.crop(box)
        c.save(SAMPLES / f"{name}.png", "PNG", optimize=True)

    # bg_07 (behind code pill): clean zoomed mirror of hero couple faces (zero black-pill residue!)
    h_im = src.crop((306, 314, 594, 620)).transpose(Image.FLIP_LEFT_RIGHT)
    h_im.save(SAMPLES / "bg_07.png", "PNG", optimize=True)

    # Build quick 3x3 diagnostic sheet of sample crops (saved in scratch, not committed)
    scratch = Path(r"C:\Users\ADMIN\.gemini\antigravity\brain\e9f45b3b-a5ca-4897-8dc0-5a9e0b92c003\scratch")
    scratch.mkdir(parents=True, exist_ok=True)
    order = ["hero_color", "bg_01", "bg_02", "bg_03", "bg_04", "bg_05", "bg_06", "bg_07", "bg_08"]
    sheet = Image.new("RGB", (3 * 220 + 40, 3 * 220 + 40), (30, 30, 34))
    for i, k in enumerate(order):
        r, c = divmod(i, 3)
        im = Image.open(SAMPLES / f"{k}.png").convert("RGB")
        im.thumbnail((208, 208), Image.LANCZOS)
        sheet.paste(im, (14 + c * 220, 14 + r * 220))
    sheet.save(scratch / "sample_crops_check.jpg", "JPEG", quality=90)


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    SAMPLES.mkdir(parents=True, exist_ok=True)
    extract_vendor_guide()
    plaque_alpha = make_plaque_mask()
    make_slot_masks(plaque_alpha)
    make_player_dock()
    make_player_icons()
    make_code_bar()
    crop_sample_photos()
    print("[OK] Prepared all modular PNG assets & sample photos for Car_Visor_Music_Clip.psd")


if __name__ == "__main__":
    main()
