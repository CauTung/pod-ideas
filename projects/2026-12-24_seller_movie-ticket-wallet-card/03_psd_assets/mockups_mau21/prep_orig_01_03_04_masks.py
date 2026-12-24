#!/usr/bin/env python3
"""Generate pixel-exact old-card masks (547/548/554 + 1600x1600) for Scenes 01, 03, and 04.

Tuned from coordinate-grid visual audit:
- Zero uncovered card slivers (white/black/photo edges)
- Zero stars, glowing LED bulbs, or blush-pink leather wallet stitches touched
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
OUT_DIR = HERE / "scenes_orig"


def save_outputs(sid: str, sq_im: Image.Image, mask_im: Image.Image) -> None:
    side = sq_im.size[0]
    m_raw = OUT_DIR / f"orig_{sid}_old_cards_mask_{side}.png"
    mask_im.save(m_raw, "PNG")

    m_1600 = mask_im.resize((1600, 1600), Image.NEAREST)
    m_1600_np = (np.asarray(m_1600) > 127).astype(np.uint8) * 255
    m_1600_path = OUT_DIR / f"orig_{sid}_old_cards_mask_1600.png"
    Image.fromarray(m_1600_np, mode="L").save(m_1600_path, "PNG")

    diag = np.asarray(sq_im, dtype=np.float32).copy()
    sel = np.asarray(mask_im) > 127
    diag[sel] = diag[sel] * 0.42 + np.array([255.0, 0.0, 60.0], dtype=np.float32) * 0.58
    diag_im = Image.fromarray(np.clip(diag, 0, 255).astype(np.uint8), mode="RGB")
    dr = ImageDraw.Draw(diag_im)
    for g_pos in range(100, side, 100):
        dr.line([(g_pos, 0), (g_pos, side)], fill=(0, 255, 255), width=1)
        dr.line([(0, g_pos), (side, g_pos)], fill=(0, 255, 255), width=1)
        dr.text((g_pos + 2, 2), str(g_pos), fill=(0, 255, 255))
        dr.text((2, g_pos + 2), str(g_pos), fill=(0, 255, 255))
    diag_path = OUT_DIR / f"_diag_{sid}_mask_check.jpg"
    diag_im.save(diag_path, "JPEG", quality=93)
    print(f"[OK] {sid}: saved {m_1600_path.name} + {diag_path.name}")


def prep_01_sage() -> None:
    sq = Image.open(OUT_DIR / "orig_01_sage_raw_sq.png").convert("RGB")
    side = sq.size[0]
    m = Image.new("L", (side, side), 0)
    dr = ImageDraw.Draw(m)

    # Left vertical couple photo card (tilted CCW)
    dr.polygon([(20, 187), (190, 140), (288, 381), (121, 452)], fill=255)
    # Right vertical white "Dear Ron" card (tilted CW) — generous bottom & left coverage
    dr.polygon([(324, 99), (510, 144), (427, 405), (248, 356)], fill=255)

    # Protect metallic stars & glowing LED bulbs (tight bounds so no card white slivers remain)
    dr.ellipse((247, 194, 286, 236), fill=0)                        # center bronze star
    dr.polygon([(462, 249), (498, 253), (495, 297), (459, 295)], fill=0)  # right gold star
    dr.ellipse((20, 338, 78, 392), fill=0)                          # mid-left gold star
    dr.ellipse((258, 418, 314, 468), fill=0)                        # bottom-center gold star
    dr.ellipse((200, 108, 240, 155), fill=0)                        # upper-mid-left bulb
    dr.ellipse((294, 92, 329, 134), fill=0)                         # upper-mid bulb
    dr.ellipse((420, 96, 458, 129), fill=0)                         # top-right-card bulb
    dr.ellipse((444, 382, 496, 426), fill=0)                        # lower-right bulb

    save_outputs("01_sage", sq, m)


def prep_03_sage_cozy() -> None:
    sq = Image.open(OUT_DIR / "orig_03_sage_cozy_raw_sq.png").convert("RGB")
    side = sq.size[0]
    m = Image.new("L", (side, side), 0)
    dr = ImageDraw.Draw(m)

    # Left Lakers couple card (tilted CCW)
    dr.polygon([(12, 134), (235, 104), (303, 434), (78, 480)], fill=255)
    # Right black "My Boo" card (tilted CW) — catches full left wedge behind left card + bottom edge
    dr.polygon([(286, 99), (519, 129), (455, 460), (256, 432)], fill=255)

    # Protect bright LED bulbs & lower-right yellow star (top at y=457 so black corner gets filled)
    dr.ellipse((405, 68, 446, 109), fill=0)
    dr.ellipse((315, 66, 350, 102), fill=0)
    dr.ellipse((0, 250, 24, 300), fill=0)
    dr.ellipse((0, 472, 40, 528), fill=0)
    dr.ellipse((510, 406, 548, 464), fill=0)
    dr.polygon([(428, 457), (488, 457), (488, 492), (428, 492)], fill=0)

    save_outputs("03_sage_cozy", sq, m)


def prep_04_sage_wallet() -> None:
    sq = Image.open(OUT_DIR / "orig_04_sage_wallet_raw_sq.png").convert("RGB")
    side = sq.size[0]
    m = Image.new("L", (side, side), 0)
    dr = ImageDraw.Draw(m)

    # Left white "Dear Ron" card (covers full edge down to bottom border)
    dr.polygon([(14, 166), (221, 179), (199, 489), (0, 487)], fill=255)

    # Right couple photo card — hugging the EXACT leather pocket lip so zero shirt sliver remains
    right_poly = [
        (281, 77),
        (489, 86),
        (487, 118),
        (485, 160),
        (482, 200),
        (469, 250),
        (447, 300),
        (425, 350),
        (405, 389),
        (264, 381),
    ]
    dr.polygon(right_poly, fill=255)

    # Protect rounded blush-pink leather strap tab peeking out to the LEFT (tight right bound)
    dr.polygon([
        (233, 128), (242, 95), (266, 80), (284, 80),
        (280, 130), (275, 188), (254, 178), (235, 152),
    ], fill=0)

    # Protect blush-pink stitched leather wallet flap strictly RIGHT of the exact pocket lip
    wallet_protect = [
        (489, 116),
        (554, 0),
        (554, 554),
        (320, 554),
        (326, 388),
        (406, 388),
        (427, 350),
        (449, 300),
        (471, 250),
        (484, 200),
        (487, 160),
    ]
    dr.polygon(wallet_protect, fill=0)

    # Protect glowing fairy lights
    dr.ellipse((46, 106, 86, 146), fill=0)
    dr.ellipse((388, 50, 430, 86), fill=0)
    dr.ellipse((480, 12, 526, 56), fill=0)
    dr.rectangle((0, 490, 554, 554), fill=0)

    save_outputs("04_sage_wallet", sq, m)


def main() -> None:
    prep_01_sage()
    prep_03_sage_cozy()
    prep_04_sage_wallet()


if __name__ == "__main__":
    main()
