#!/usr/bin/env python3
"""Extract the EXACT photographed blush-pink stitched pebbled-leather foreground wallet flap
from orig_04_sage_wallet_1600.png (100% untouched original pixels).

Measures and prints the exact stitched pocket-slit angle so the tucked horizontal Front card
aligns parallel to the real wallet pocket opening.
"""

from __future__ import annotations

import math
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ORIG_DIR = HERE / "scenes_orig"


def main() -> None:
    src = Image.open(ORIG_DIR / "orig_04_sage_wallet_1600.png").convert("RGB")
    rgb = np.asarray(src, dtype=np.uint8)
    h, w, _ = rgb.shape

    # Exact foreground stitched diagonal pocket lip traced from _diag_04_wallet_grid.jpg,
    # shifted +3 px right into leather edge so ZERO old shirt/hair flecks remain!
    lip_pts = [
        (1600, 240),
        (1600, 250),
        (1575, 300),
        (1524, 400),
        (1471, 500),
        (1420, 600),
        (1368, 700),
        (1315, 800),
        (1263, 900),
        (1211, 1000),
        (1155, 1100),
        (1148, 1114),
    ]
    # Measure exact pocket-slit angle from vertical (linear fit on lip points)
    ys = np.array([p[1] for p in lip_pts[1:-1]], dtype=np.float64)
    xs = np.array([p[0] for p in lip_pts[1:-1]], dtype=np.float64)
    slope_dx_dy, intercept = np.polyfit(ys, xs, 1)
    angle_cw_deg = math.degrees(math.atan(abs(slope_dx_dy)))
    print(f"Measured wallet pocket-slit angle: -{angle_cw_deg:.2f} deg CW (dx/dy={slope_dx_dy:.4f}, x@500={slope_dx_dy*500+intercept:.1f})")

    # Complete foreground flap polygon (strictly the FRONT stitched leather piece + snap + lower body)
    # Excludes the upper-left rounded strap tab AND excludes the old couple photo peeking out left of lip.
    flap_poly = [
        *lip_pts,
        (1108, 1185),
        (1090, 1255),
        (1106, 1280),
        (1210, 1345),
        (1360, 1435),
        (1599, 1550),
        (1600, 1550),
        (1600, 240),
    ]

    # Render supersampled 2x mask for crisp anti-aliased edge along stitched pocket lip
    scale = 2
    m_hi = Image.new("L", (w * scale, h * scale), 0)
    dr = ImageDraw.Draw(m_hi)
    dr.polygon([(x * scale, y * scale) for x, y in flap_poly], fill=255)
    m = m_hi.resize((w, h), Image.LANCZOS)

    # Gentle 0.9 px Gaussian feather along edge so leather rests organically (zero jaggy staircase)
    m_np = cv2.GaussianBlur(np.asarray(m, dtype=np.float32), (0, 0), sigmaX=0.85, sigmaY=0.85)
    # Slight trim by ~1 px along diagonal lip only? No, polygon sits right on the outer dark stitch bevel.
    rgba = np.dstack([rgb, np.clip(m_np, 0.0, 255.0).astype(np.uint8)])
    out_path = ORIG_DIR / "orig_04_wallet_flap.png"
    Image.fromarray(rgba, mode="RGBA").save(out_path, "PNG", optimize=True)
    print(f"[OK] Saved {out_path}")

    # Green-screen diagnostic crop centered on wallet pocket lip
    a = (m_np[..., None] / 255.0)
    green = np.full_like(rgb, [20, 220, 40], dtype=np.float32)
    comp = (rgb.astype(np.float32) * a + green * (1.0 - a)).clip(0, 255).astype(np.uint8)
    diag_path = ORIG_DIR / "_diag_04_wallet_flap.jpg"
    Image.fromarray(comp, mode="RGB").crop((960, 200, 1600, 1380)).save(diag_path, "JPEG", quality=93)
    print(f"[DIAG] Saved {diag_path}")


if __name__ == "__main__":
    main()
