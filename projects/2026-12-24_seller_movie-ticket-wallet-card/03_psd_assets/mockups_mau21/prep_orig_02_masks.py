#!/usr/bin/env python3
"""Prepare square-cropped original Scene 02 photo + precise mask of the 2 old vertical cards.

Draws a red-overlay diagnostic image so we can visually confirm via read_file that NO gold
stars, glowing fairy-light bulbs, or bottom silky pink fur mounds are erased by Photoshop
Content-Aware Fill.
"""

from __future__ import annotations

from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw

REF_SRC = Path(
    r"C:\Users\ADMIN\.gemini\antigravity\brain\e9f45b3b-a5ca-4897-8dc0-5a9e0b92c003\.user_uploaded\media_1798101995754_9ba650b6.jpg"
)
HERE = Path(__file__).resolve().parent
OUT_DIR = HERE / "scenes_orig"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    raw = Image.open(REF_SRC).convert("RGB")
    w, h = raw.size
    print(f"Loaded ref: {w}x{h}")
    # Crop 2px top/bottom to exact square 554x554
    side = min(w, h)
    top = (h - side) // 2
    left = (w - side) // 2
    sq = raw.crop((left, top, left + side, top + side))
    sq_path = OUT_DIR / "orig_02_pink_raw_sq.png"
    sq.save(sq_path, "PNG")
    print(f"Saved square crop: {sq_path} ({sq.size})")

    arr = np.asarray(sq, dtype=np.float32)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]

    # Locate the exact 4 corners of each old vertical card (in 554x554 coords)
    # Build polygon mask covering ONLY the exposed upper/body regions of BOTH old vertical cards,
    # stopping carefully above the rising bottom silky pink fur mound AND excluding the center
    # gold star & glowing fairy-light bulbs!
    mask = Image.new("L", (side, side), 0)
    dr = ImageDraw.Draw(mask)

    # Left vertical card (tilted counterclockwise)
    left_card_poly = [
        (3, 158),
        (190, 129),
        (264, 362),
        (254, 376),
        (206, 405),
        (152, 426),
        (100, 446),
        (82, 428),
        (66, 392),
        (3, 170),
    ]

    # Right vertical card (tilted clockwise)
    right_card_poly = [
        (344, 108),
        (534, 160),
        (488, 298),
        (472, 304),
        (466, 332),
        (441, 440),
        (422, 444),
        (388, 412),
        (376, 394),
        (356, 374),
        (320, 366),
        (292, 354),
        (254, 366),
        (250, 356),
        (294, 232),
    ]

    dr.polygon(left_card_poly, fill=255)
    dr.polygon(right_card_poly, fill=255)

    m_np = np.asarray(mask, dtype=np.uint8).copy()

    # Protect:
    # 1) Genuine bright silky pastel-pink fur rising over the bottom crest of the RIGHT card (x >= 250, y >= 340)
    ys = np.arange(side)[:, None]
    xs = np.arange(side)[None, :]
    is_pink_fur = (r > 155) & (g > 85) & (b > 82) & (r > g + 22) & (r > b + 20)
    protect_right_fur = is_pink_fur & (ys >= 342) & (xs >= 248)
    # 2) Protect bottom-left pink fur ONLY below y=408 (so his hand at y~382..402 stays cleanly masked!)
    protect_left_bottom = is_pink_fur & (ys >= 412) & (xs <= 248)
    m_np[protect_right_fur | protect_left_bottom] = 0

    # Also ensure the red heart inside the right-card fur crest (~x 335..358, y 382..402) gets filled
    p_img = Image.fromarray(m_np, mode="L")
    p_dr = ImageDraw.Draw(p_img)
    # Explicitly mask the little red heart on the black card just above the bottom bulb
    p_dr.ellipse((333, 381, 356, 402), fill=255)
    # Center metallic gold star right at x~268, y~262 (keep untouched!)
    p_dr.ellipse((236, 234, 287, 286), fill=0)
    # Bright fairy-light bulb just left of right card upper edge (x~292, y~218)
    p_dr.ellipse((275, 200, 306, 233), fill=0)
    # Small bulb on right edge of right card (x~482, y~318)
    p_dr.ellipse((469, 304, 498, 336), fill=0)
    # Small bulb near bottom-left edge of left card (x~83, y~438)
    p_dr.ellipse((70, 424, 96, 449), fill=0)
    # Small bulb near bottom-right of center fur mound (x~340, y~415)
    p_dr.ellipse((325, 400, 360, 434), fill=0)

    # Dilate mask slightly? No, polygon already has ~3-4px padding outside outer edges.
    # Save 554x554 mask and 1600x1600 mask
    m_554_path = OUT_DIR / "orig_02_old_cards_mask_554.png"
    p_img.save(m_554_path, "PNG")

    m_1600 = p_img.resize((1600, 1600), Image.NEAREST)
    # Slight smooth 1px rounding for clean Photoshop selection
    m_1600_np = (np.asarray(m_1600) > 127).astype(np.uint8) * 255
    m_1600_path = OUT_DIR / "orig_02_old_cards_mask_1600.png"
    Image.fromarray(m_1600_np, mode="L").save(m_1600_path, "PNG")

    # Save diagnostic overlay (red tint = region to erase & Content-Aware Fill)
    diag = np.asarray(sq, dtype=np.float32).copy()
    sel = np.asarray(p_img) > 127
    diag[sel] = diag[sel] * 0.45 + np.array([255, 0, 60], dtype=np.float32) * 0.55
    # Draw coordinate grid every 100px for super easy exact adjustment
    diag_im = Image.fromarray(np.clip(diag, 0, 255).astype(np.uint8), mode="RGB")
    d_dr = ImageDraw.Draw(diag_im)
    for g_pos in range(100, side, 100):
        d_dr.line([(g_pos, 0), (g_pos, side)], fill=(0, 255, 255), width=1)
        d_dr.line([(0, g_pos), (side, g_pos)], fill=(0, 255, 255), width=1)
        d_dr.text((g_pos + 3, 3), str(g_pos), fill=(0, 255, 255))
        d_dr.text((3, g_pos + 3), str(g_pos), fill=(0, 255, 255))
    diag_path = OUT_DIR / "_diag_02_mask_check.jpg"
    diag_im.save(diag_path, "JPEG", quality=92)
    print(f"Saved mask diagnostic: {diag_path}")


if __name__ == "__main__":
    main()
