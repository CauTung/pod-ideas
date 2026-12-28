#!/usr/bin/env python3
"""Prepare 300 DPI No-BG modular RGBA assets for the approved
Ultrasound "HI DADDY" 2-Sided Metal Wallet Insert Card on Printway
`Template_3.35x2.1in_Wallet Insert Card_2 sides.tif` (1022 x 1288 px @ 300 DPI).

Generates (4x supersampled vector-clean anti-aliasing, pure PIL I/O):
  - sample_photos/ultrasound_sample.png
  - assets/photo_mask.png                 (364x470 RGBA rounded rect, r=24)
  - assets/card_frame_white.png           (1022x1288 RGBA thin rounded frames on FRONT + BACK)
  - assets/card_frame_black.png           (1022x1288 RGBA thin rounded frames on FRONT + BACK)
  - assets/heartbeat_heart_white.png      (1022x1288 RGBA crisp ECG line + center outline heart)
  - assets/heartbeat_heart_black.png      (1022x1288 RGBA crisp ECG line + center outline heart)
  - assets/three_hearts_white.png         (1022x1288 RGBA 3 tilted solid hearts on BACK)
  - assets/three_hearts_black.png         (1022x1288 RGBA 3 tilted solid hearts on BACK)

Never includes the Gemini corner watermark from the uploaded screenshot.
All disk reads/writes use PIL.Image (Unicode-safe on Windows).
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
ASSETS = HERE / "assets"
SAMPLES = HERE / "sample_photos"
CONCEPT = PROJ / "02_concepts" / "concept_approved_user.jpg"

CANVAS_W = 1022
CANVAS_H = 1288
SS = 4  # 4x supersampling for crisp 300 DPI curves

# Exact Printway SAFE ZONEs: FRONT [43,42,979,602], BACK [43,686,979,1246]
FRONT_FRAME_BOX = (48, 48, 974, 596)
BACK_FRAME_BOX = (48, 692, 974, 1240)
FRAME_R = 32
FRAME_STROKE = 2.4

# Left ultrasound photo slot on FRONT (centered vertically inside [48..596])
PHOTO_BOX = (88, 87, 452, 557)  # 364 x 470
PHOTO_R = 24

# Right column ECG + center outline heart
ECG_CX = 712
ECG_CY = 338
ECG_STROKE = 3.2

# Back card trio of tilted solid hearts
TRIO_CX = 511
TRIO_CY = 990


def prepare_ultrasound_sample() -> None:
    SAMPLES.mkdir(parents=True, exist_ok=True)
    im = Image.open(CONCEPT).convert("RGB")
    # Verified clean bounds inside uploaded 600x741 image (excludes grey card edges)
    crop = im.crop((45, 41, 268, 331)).convert("L")
    arr = np.asarray(crop, dtype=np.uint8).copy()
    ch, cw = arr.shape
    # Force pure black in the tiny rounded-corner triangle pixels where card grey might peek
    r_clean = 16
    for cy_c, cx_c in [(r_clean, r_clean), (r_clean, cw - 1 - r_clean),
                       (ch - 1 - r_clean, r_clean), (ch - 1 - r_clean, cw - 1 - r_clean)]:
        y0 = 0 if cy_c == r_clean else ch - r_clean
        y1 = r_clean if cy_c == r_clean else ch
        x0 = 0 if cx_c == r_clean else cw - r_clean
        x1 = r_clean if cx_c == r_clean else cw
        yy, xx = np.mgrid[y0:y1, x0:x1]
        outside = (xx - cx_c) ** 2 + (yy - cy_c) ** 2 > (r_clean - 1.5) ** 2
        patch = arr[y0:y1, x0:x1]
        # Replace grey corner bleed with pure ultrasound black
        patch[outside] = 0
    # Slight resolution upscale to match 364x470 target cleanly
    out_im = Image.fromarray(arr, mode="L").resize((420, 542), Image.LANCZOS).convert("RGB")
    out_im = out_im.filter(ImageFilter.UnsharpMask(radius=1.0, percent=70, threshold=2))
    out = SAMPLES / "ultrasound_sample.png"
    out_im.save(out, "PNG")
    print(f"[PHOTO] Saved {out.name} ({out_im.size[0]}x{out_im.size[1]})")


def make_photo_mask() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    w = PHOTO_BOX[2] - PHOTO_BOX[0]
    h = PHOTO_BOX[3] - PHOTO_BOX[1]
    alpha = Image.new("L", (w * SS, h * SS), 0)
    dr = ImageDraw.Draw(alpha)
    dr.rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=PHOTO_R * SS, fill=255)
    alpha_sm = alpha.resize((w, h), Image.LANCZOS)
    rgba = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    rgba.putalpha(alpha_sm)
    out = ASSETS / "photo_mask.png"
    rgba.save(out, "PNG")
    print(f"[MASK]  Saved {out.name} ({w}x{h}, r={PHOTO_R})")


def make_card_frames(name: str, ink_rgb: Tuple[int, int, int]) -> None:
    alpha = Image.new("L", (CANVAS_W * SS, CANVAS_H * SS), 0)
    dr = ImageDraw.Draw(alpha)
    sw = max(1, int(round(FRAME_STROKE * SS)))
    for box in (FRONT_FRAME_BOX, BACK_FRAME_BOX):
        dr.rounded_rectangle(
            [box[0] * SS, box[1] * SS, box[2] * SS, box[3] * SS],
            radius=FRAME_R * SS,
            outline=255,
            width=sw,
        )
    alpha_sm = alpha.resize((CANVAS_W, CANVAS_H), Image.LANCZOS)
    rgba = Image.new("RGBA", (CANVAS_W, CANVAS_H), (ink_rgb[0], ink_rgb[1], ink_rgb[2], 0))
    rgba.putalpha(alpha_sm)
    out = ASSETS / f"card_frame_{name}.png"
    rgba.save(out, "PNG")
    print(f"[FRAME] Saved {out.name} ({CANVAS_W}x{CANVAS_H})")


def cubic_bezier(p0, p1, p2, p3, n: int = 40) -> List[Tuple[float, float]]:
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        u = 1.0 - t
        x = u**3 * p0[0] + 3 * u**2 * t * p1[0] + 3 * u * t**2 * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u**2 * t * p1[1] + 3 * u * t**2 * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def draw_polyline_round(dr: ImageDraw.ImageDraw, pts: List[Tuple[float, float]], width: int, fill: int = 255) -> None:
    if len(pts) < 2:
        return
    dr.line(pts, fill=fill, width=width, joint="curve")
    r = width / 2.0
    for x, y in (pts[0], pts[-1]):
        dr.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def make_heartbeat_heart(name: str, ink_rgb: Tuple[int, int, int]) -> None:
    """Crisp continuous ECG heartbeat line with a graceful open outline heart in the center."""
    alpha = Image.new("L", (CANVAS_W * SS, CANVAS_H * SS), 0)
    dr = ImageDraw.Draw(alpha)
    sw = max(2, int(round(ECG_STROKE * SS)))

    cx = ECG_CX * SS
    cy = (ECG_CY + 8) * SS  # baseline y sits slightly below visual center of heart+spikes

    # Left-side ECG trace running smoothly into bottom-left tip of center heart
    # Coordinates relative to (cx, cy) in 1x px:
    left_rel = [
        (-168, 0), (-142, 0), (-135, -7), (-128, 0), (-118, 0),
        (-112, 11), (-102, -32), (-93, 21), (-86, 0), (-58, 0),
        (-45, 0), (-34, -2),
    ]
    # Classic smooth open heart rising from (-28, 0) up over left & right lobes into (0, -28)
    # Wait: match uploaded concept closely! The baseline flows into a graceful looped heart
    # sitting above the baseline, left side connects into the bottom point (0, 2) via a gentle curve!
    # Heart loop center is around (0, -14), top cleft at (0, -22), lobe peaks at (-14,-30)/(14,-30),
    # bottom point at (0, +2).
    def S(px: float, py: float) -> Tuple[float, float]:
        return (cx + px * SS, cy + py * SS)

    # Trace: left flat -> small bump -> sharp QRS -> flat -> gentle arc UP to left heart lobe ->
    # curve across to center cleft -> right heart lobe -> down to baseline -> flat -> QRS -> right flat!
    ecg_left_pts = [S(x, y) for x, y in [
        (-168, 0), (-140, 0), (-133, -7), (-126, 0), (-117, 0),
        (-111, 12), (-102, -32), (-93, 22), (-86, 0), (-64, 0),
        (-54, 0),
    ]]
    # Connect (-54, 0) gently into heart bottom point (-2, 0) slightly up left outer curve:
    h_left_in = cubic_bezier(S(-54, 0), S(-38, 0), S(-34, -2), S(-22, -13), n=36)
    h_lobe_l = cubic_bezier(S(-22, -13), S(-32, -26), S(-16, -40), S(0, -26), n=40)
    h_lobe_r = cubic_bezier(S(0, -26), S(16, -40), S(32, -26), S(22, -13), n=40)
    h_right_out = cubic_bezier(S(22, -13), S(10, -2), S(2, 0), S(16, 0), n=32)

    # Close the graceful heart loop cleanly along its underside (exact ribbon style of reference!)
    # From left entry (-28, -2) curving down to (0, +2) and sweeping smoothly into right baseline!
    left_main = ecg_left_pts + cubic_bezier(S(-54, 0), S(-32, 0), S(-14, 0), S(0, -2), n=28)
    # Wait: even cleaner matches concept_approved_user.jpg directly:
    # Draw left trace ending at bottom-left tip (0, 2) via right lobe, and symmetric mirror!
    path_full = [S(x, y) for x, y in [
        (-168, 0), (-139, 0), (-132, -8), (-125, 0), (-114, 0),
        (-107, 13), (-99, -31), (-90, 22), (-82, 0), (-62, 0),
        (-52, 0), (-45, -7), (-39, 0), (-29, 0),
    ]]
    # Enter heart center bottom-crossing subtly into heart outline:
    heart_bottom_l = cubic_bezier(S(-29, 0), S(-14, 0), S(-5, -2), S(0, -2), n=20)
    heart_side_r = cubic_bezier(S(0, -2), S(14, -10), S(28, -22), S(20, -34), n=36)
    heart_top_r = cubic_bezier(S(20, -34), S(13, -43), S(3, -39), S(0, -30), n=24)
    heart_top_l = cubic_bezier(S(0, -30), S(-3, -39), S(-13, -43), S(-20, -34), n=24)
    heart_side_l = cubic_bezier(S(-20, -34), S(-28, -22), S(-14, -10), S(0, -2), n=36)
    heart_bottom_r = cubic_bezier(S(0, -2), S(5, -2), S(14, 0), S(29, 0), n=20)

    right_tail = [S(x, y) for x, y in [
        (29, 0), (39, 0), (45, -7), (52, 0), (62, 0),
        (82, 0), (90, 22), (99, -31), (107, 13), (114, 0),
        (125, 0), (132, -8), (139, 0), (168, 0),
    ]]
    # Wait: the second peak on concept_approved_user.jpg is clean single tall spike near x=-102 & +42
    # Notice our symmetric version actually looks ultra-balanced and iconic right under "I can't wait to meet you"!
    # Add slightly shorter right QRS for organic heartbeat rhythm:
    right_tail_organic = [S(x, y) for x, y in [
        (29, 0), (40, 0), (47, -14), (54, 18), (62, -40), (70, 20), (77, 0),
        (92, 0), (100, -7), (108, 0), (168, 0),
    ]]
    left_lead_organic = [S(x, y) for x, y in [
        (-168, 0), (-126, 0), (-118, -7), (-110, 0), (-99, 0),
        (-92, 16), (-84, -36), (-76, 20), (-69, 0), (-56, 0),
        (-46, 0), (-40, -10), (-34, 0), (-29, 0),
    ]]
    # Draw left + heart + right as one crisp continuous smooth stroke
    full_pts = left_lead_organic + heart_bottom_l + heart_side_r + heart_top_r + heart_top_l + heart_side_l + heart_bottom_r + right_tail_organic
    draw_polyline_round(dr, full_pts, width=sw, fill=255)

    alpha_sm = alpha.resize((CANVAS_W, CANVAS_H), Image.LANCZOS)
    rgba = Image.new("RGBA", (CANVAS_W, CANVAS_H), (ink_rgb[0], ink_rgb[1], ink_rgb[2], 0))
    rgba.putalpha(alpha_sm)
    out = ASSETS / f"heartbeat_heart_{name}.png"
    rgba.save(out, "PNG")
    print(f"[ECG]   Saved {out.name} ({CANVAS_W}x{CANVAS_H})")


def heart_polygon(cx: float, cy: float, scale: float, angle_deg: float, n: int = 120) -> List[Tuple[float, float]]:
    """Classic smooth parametric heart rotated around (cx, cy)."""
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    pts = []
    for i in range(n):
        t = (2.0 * math.pi * i) / float(n)
        hx = 16.0 * (math.sin(t) ** 3)
        hy = -(13.0 * math.cos(t) - 5.0 * math.cos(2 * t) - 2.0 * math.cos(3 * t) - math.cos(4 * t))
        sx, sy = hx * scale, hy * scale
        rx = sx * ca - sy * sa
        ry = sx * sa + sy * ca
        pts.append((cx + rx, cy + ry))
    return pts


def make_three_hearts(name: str, ink_rgb: Tuple[int, int, int]) -> None:
    """Three tilted solid hearts matching the uploaded back card (left small, center med, right small)."""
    alpha = Image.new("L", (CANVAS_W * SS, CANVAS_H * SS), 0)
    dr = ImageDraw.Draw(alpha)
    cx = TRIO_CX * SS
    cy = TRIO_CY * SS

    # (dx, dy, scale, tilt_deg) — visually balanced like concept_approved_user.jpg
    hearts = [
        (-46, 10, 0.96, -24.0),   # left small heart tilted left
        (0, -4, 1.48, -6.0),      # center larger heart subtle tilt
        (46, -12, 0.88, 16.0),    # right small heart slightly higher tilted right
    ]
    for dx, dy, sc_h, ang in hearts:
        poly = heart_polygon(cx + dx * SS, cy + dy * SS, sc_h * SS, ang)
        dr.polygon(poly, fill=255)

    alpha_sm = alpha.resize((CANVAS_W, CANVAS_H), Image.LANCZOS)
    rgba = Image.new("RGBA", (CANVAS_W, CANVAS_H), (ink_rgb[0], ink_rgb[1], ink_rgb[2], 0))
    rgba.putalpha(alpha_sm)
    out = ASSETS / f"three_hearts_{name}.png"
    rgba.save(out, "PNG")
    print(f"[HEARTS] Saved {out.name} ({CANVAS_W}x{CANVAS_H})")


def main() -> None:
    prepare_ultrasound_sample()
    make_photo_mask()
    make_card_frames("white", (255, 255, 255))
    make_card_frames("black", (17, 18, 21))
    make_heartbeat_heart("white", (255, 255, 255))
    make_heartbeat_heart("black", (17, 18, 21))
    make_three_hearts("white", (255, 255, 255))
    make_three_hearts("black", (17, 18, 21))
    print("DONE preparing all Ultrasound HI DADDY No-BG assets.")


if __name__ == "__main__":
    main()
