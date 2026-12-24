#!/usr/bin/env python3
"""Prepare modular assets & ES3 manifest for Couple Admit-One Movie Ticket Wallet Card PSDs.

Matches Printway 3.35" x 2.1" 2-sided Metal Wallet Insert Card template:
  Canvas:   1022 x 1288 px @ 300 DPI (RGB 8-bit)
  Divider:  y = 643..645 (FRONT y=0..644, BACK y=644..1288)
  Die-cut:  FRONT [8, 7, 1013, 637], BACK [8, 651, 1013, 1281]
  SafeZone: FRONT [43, 42, 979, 602], BACK [43, 686, 979, 1246]

Outputs:
  03_psd_assets/assets/*.png
  03_psd_assets/assets/demo_photos/*.png
  03_psd_assets/assets/ticket_manifest.jsxinc
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1022, 1288
HALF_H = 644
PERF_X = 552
SS = 2  # Supersampling factor for razor-sharp rotated filmstrips & icons

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
DEMOS = ASSETS / "demo_photos"
ASSETS.mkdir(parents=True, exist_ok=True)
DEMOS.mkdir(parents=True, exist_ok=True)

# Source mockups approved by user
BROWN_MOCKUP = Path(
    r"C:\Users\ADMIN\.gemini\antigravity\brain\e9f45b3b-a5ca-4897-8dc0-5a9e0b92c003\.user_uploaded\media_1798083151462_8f263074.jpg"
)
SILVER_MOCKUP = Path(
    r"C:\Users\ADMIN\.gemini\antigravity\brain\e9f45b3b-a5ca-4897-8dc0-5a9e0b92c003\.user_uploaded\media_1798083151490_b01c57e6.jpg"
)
BROWN_1PHOTO_REF = HERE.parent / "02_concepts" / "diagonal_film_v3" / "diagonal_01_1photo_brown.png"


def make_brushed_metal(
    width: int,
    height: int,
    base_rgb: Tuple[int, int, int],
    grain_amp: float = 3.6,
    sheen_amp: float = 10.0,
    seed: int = 42,
    micro_noise: float = 1.2,
) -> Image.Image:
    """Create realistic horizontal brushed metal / satin enamel texture."""
    rng = np.random.default_rng(seed)
    base = np.zeros((height, width, 3), dtype=np.float32)
    base[..., 0], base[..., 1], base[..., 2] = base_rgb

    # Horizontal brushed streaks
    row_noise = rng.normal(0.0, grain_amp, size=(height, 1)).astype(np.float32)
    streak = rng.normal(0.0, grain_amp * 0.55, size=(height, max(8, width // 18))).astype(np.float32)
    streak_img = Image.fromarray(np.clip(streak * 8 + 128, 0, 255).astype(np.uint8), mode="L")
    streak_img = streak_img.resize((width, height), Image.BICUBIC)
    streak_f = (np.asarray(streak_img, dtype=np.float32) - 128.0) / 8.0

    # Soft diagonal sheen across surface
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    u = xx / max(1.0, width - 1.0)
    v = yy / max(1.0, height - 1.0)
    sheen = sheen_amp * (0.55 * (1.0 - np.abs(u * 0.8 + v * 0.6 - 0.65) * 1.45))

    fine = rng.normal(0.0, micro_noise, size=(height, width)).astype(np.float32)
    delta = (row_noise + streak_f + sheen + fine)[..., None]
    out = np.clip(base + delta, 0, 255).astype(np.uint8)
    return Image.fromarray(out, mode="RGB")


def make_matte_parchment(
    width: int, height: int, base_rgb: Tuple[int, int, int], seed: int = 77
) -> Image.Image:
    """Create delicate matte warm cream parchment grain."""
    rng = np.random.default_rng(seed)
    base = np.zeros((height, width, 3), dtype=np.float32)
    base[..., 0], base[..., 1], base[..., 2] = base_rgb

    fine = rng.normal(0.0, 1.8, size=(height, width, 1)).astype(np.float32)
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    u = (xx / max(1.0, width - 1.0)) - 0.45
    v = (yy / max(1.0, height - 1.0)) - 0.35
    vig = -5.5 * (u * u + v * v)
    out = np.clip(base + fine + vig[..., None], 0, 255).astype(np.uint8)
    return Image.fromarray(out, mode="RGB")


def save_tight_rgba(im: Image.Image, out_path: Path) -> Tuple[int, int, int, int]:
    """Crop RGBA image tightly to non-transparent bbox and return (x0, y0, x1, y1)."""
    bbox = im.getbbox()
    if bbox is None:
        im.save(out_path, "PNG", optimize=True)
        return (0, 0, im.width, im.height)
    cropped = im.crop(bbox)
    cropped.save(out_path, "PNG", optimize=True)
    return bbox


def build_bg_surfaces() -> dict:
    meta = {}
    # Brown espresso front stub (x=552..1022, y=0..644)
    stub_brown = make_brushed_metal(W - PERF_X, HALF_H, (52, 32, 22), grain_amp=2.6, sheen_amp=14.0, seed=11)
    # Soft warm shadow right beside the perforation fold
    arr = np.asarray(stub_brown, dtype=np.float32)
    fold_x = np.arange(W - PERF_X, dtype=np.float32)
    fold_sh = np.clip(fold_x / 36.0, 0.0, 1.0)
    fold_mul = 0.78 + 0.22 * fold_sh
    arr *= fold_mul[None, :, None]
    stub_brown = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
    stub_brown.save(ASSETS / "bg_brown_stub_front.png", "PNG", optimize=True)
    meta["bg_brown_stub"] = (PERF_X, 0)

    # Dark warm espresso base behind the soft-feathered blurred photo edge
    base_brown_photo = make_brushed_metal(PERF_X + 8, HALF_H, (36, 22, 16), grain_amp=1.5, sheen_amp=4.0, seed=12)
    base_brown_photo.save(ASSETS / "bg_brown_photo_base.png", "PNG", optimize=True)
    meta["bg_brown_photo_base"] = (0, 0)

    # Warm cream parchment back (x=0..1022, y=644..1288)
    cream_back = make_matte_parchment(W, HALF_H, (244, 236, 222), seed=21)
    cream_back.save(ASSETS / "bg_cream_back.png", "PNG", optimize=True)
    meta["bg_cream_back"] = (0, HALF_H)

    # Brushed silver stainless steel front full & back
    silver_front = make_brushed_metal(W, HALF_H, (226, 229, 233), grain_amp=3.1, sheen_amp=12.0, seed=31, micro_noise=1.3)
    # Subtle soft sheen gradient so it matches Image 2
    s_arr = np.asarray(silver_front, dtype=np.float32)
    xx = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :, None]
    yy = np.linspace(0.0, 1.0, HALF_H, dtype=np.float32)[:, None, None]
    s_arr += (8.0 * np.cos((xx - 0.15) * math.pi) * np.cos((yy - 0.25) * math.pi * 0.8))
    silver_front = Image.fromarray(np.clip(s_arr, 0, 255).astype(np.uint8), mode="RGB")
    silver_front.save(ASSETS / "bg_silver_full_front.png", "PNG", optimize=True)
    meta["bg_silver_full_front"] = (0, 0)

    silver_stub = silver_front.crop((PERF_X, 0, W, HALF_H))
    # Subtle shadow along perforation seam
    ss_arr = np.asarray(silver_stub, dtype=np.float32)
    fx = np.clip(np.arange(W - PERF_X, dtype=np.float32) / 28.0, 0.0, 1.0)
    ss_arr *= (0.94 + 0.06 * fx)[None, :, None]
    silver_stub = Image.fromarray(np.clip(ss_arr, 0, 255).astype(np.uint8), mode="RGB")
    silver_stub.save(ASSETS / "bg_silver_stub_front.png", "PNG", optimize=True)
    meta["bg_silver_stub"] = (PERF_X, 0)

    silver_back = make_brushed_metal(W, HALF_H, (226, 229, 233), grain_amp=3.0, sheen_amp=13.0, seed=32, micro_noise=1.3)
    silver_back.save(ASSETS / "bg_silver_back.png", "PNG", optimize=True)
    meta["bg_silver_back"] = (0, HALF_H)

    return meta


def build_bg_photo_mask() -> Tuple[int, int, int, int]:
    """Soft-brush feathered right-edge mask for BG_PHOTO_BLURRED (x=0..556, y=0..644)."""
    mw = PERF_X + 2
    alpha = np.full((HALF_H, mw), 255, dtype=np.float32)
    # Soft cosine feather across x = 496..554
    x_start, x_end = 496, mw
    for x in range(x_start, x_end):
        t = (x - x_start) / max(1.0, (x_end - x_start - 1))
        val = 0.5 * (1.0 + math.cos(math.pi * t))
        alpha[:, x] = 255.0 * val
    rgba = np.zeros((HALF_H, mw, 4), dtype=np.uint8)
    rgba[..., :3] = 255
    rgba[..., 3] = np.clip(alpha, 0, 255).astype(np.uint8)
    Image.fromarray(rgba, mode="RGBA").save(ASSETS / "mask_bg_photo_feathered.png", "PNG", optimize=True)
    return (0, 0, mw, HALF_H)


def draw_rounded_rect(draw: ImageDraw.ImageDraw, box, radius: int, fill):
    draw.rounded_rectangle(box, radius=radius, fill=fill)


def add_drop_shadow(layer_rgba: Image.Image, offset: Tuple[int, int], blur_px: float, opacity: int) -> Image.Image:
    """Composite realistic soft drop shadow behind an RGBA layer."""
    alpha = layer_rgba.split()[3]
    sh = Image.new("RGBA", layer_rgba.size, (0, 0, 0, 0))
    sh_alpha = alpha.point(lambda a: int(a * (opacity / 255.0)))
    black = Image.new("RGBA", layer_rgba.size, (10, 8, 8, 255))
    sh.paste(black, offset, sh_alpha)
    sh = sh.filter(ImageFilter.GaussianBlur(blur_px))
    sh.alpha_composite(layer_rgba)
    return sh


def build_1photo_filmstrip() -> dict:
    """Build tilted (-6.8 deg CCW) jet-black 35mm single-frame overlay + aperture mask."""
    cx, cy = 272, 322
    angle_ccw = 6.8  # Positive PIL rotate = CCW (left side tilts UP, matching Image 2)

    fw, fh = 374, 336
    rail_w = 42
    bar_h = 22
    ap_w = fw - 2 * rail_w  # 290
    ap_h = fh - 2 * bar_h   # 292

    cw, ch = W * SS, HALF_H * SS
    canvas_frame = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas_frame)

    ox = int(round((cx - fw / 2.0) * SS))
    oy = int(round((cy - fh / 2.0) * SS))

    # Solid jet-black frame body
    draw.rectangle([ox, oy, ox + fw * SS, oy + fh * SS], fill=(13, 14, 16, 255))

    # Transparent inner photo aperture
    ax0 = ox + rail_w * SS
    ay0 = oy + bar_h * SS
    ax1 = ax0 + ap_w * SS
    ay1 = ay0 + ap_h * SS
    draw.rectangle([ax0, ay0, ax1, ay1], fill=(0, 0, 0, 0))

    # 7 crisp rounded-rect sprocket holes on left & right rails (frosted off-white so visible over dark BGs)
    hole_w, hole_h, hole_r = 21 * SS, 16 * SS, 4 * SS
    n_holes = 7
    margin_y = 26 * SS
    pitch = (fh * SS - 2 * margin_y) / (n_holes - 1)
    left_hx = ox + (rail_w * SS) // 2
    right_hx = ox + (fw - rail_w / 2.0) * SS
    for i in range(n_holes):
        hy = oy + margin_y + i * pitch
        for hx in (left_hx, right_hx):
            draw_rounded_rect(
                draw,
                [hx - hole_w // 2, hy - hole_h // 2, hx + hole_w // 2, hy + hole_h // 2],
                hole_r,
                fill=(240, 239, 235, 240),
            )

    # Rotate around card-space center (cx*SS, cy*SS)
    rot_frame = canvas_frame.rotate(angle_ccw, resample=Image.BICUBIC, center=(cx * SS, cy * SS))
    rot_frame_ds = rot_frame.resize((W, HALF_H), Image.LANCZOS)
    rot_with_shadow = add_drop_shadow(rot_frame_ds, offset=(4, 9), blur_px=12.0, opacity=105)
    ov_box = save_tight_rgba(rot_with_shadow, ASSETS / "film_1photo_overlay.png")

    # Mask (padded +3 px under black frame borders so zero seam leak)
    pad = 3 * SS
    canvas_mask = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    dm = ImageDraw.Draw(canvas_mask)
    dm.rectangle([ax0 - pad, ay0 - pad, ax1 + pad, ay1 + pad], fill=(255, 255, 255, 255))
    rot_mask = canvas_mask.rotate(angle_ccw, resample=Image.BICUBIC, center=(cx * SS, cy * SS))
    rot_mask_ds = rot_mask.resize((W, HALF_H), Image.LANCZOS)
    m_box = save_tight_rgba(rot_mask_ds, ASSETS / "mask_1photo_slot1.png")

    return {
        "overlay_box": ov_box,
        "slot1_box": m_box,
        "angle_ccw": angle_ccw,
        "center": (cx, cy),
    }


def build_4photos_filmstrip() -> dict:
    """Build diagonal (+8.4 deg CW, leaning right at top) 35mm strip with EXACTLY 4 complete frames."""
    cx, cy = 388, 322
    angle_ccw = -8.4  # Negative = CW rotation (top leans RIGHT toward perforation, matching Image 1)

    strip_w = 234
    rail_w = 32
    ap_w = strip_w - 2 * rail_w  # 170
    ap_h = 128
    bar_h = 16
    strip_h = 780  # Extends beyond y=0 and y=644 cleanly

    cw, ch = W * SS, HALF_H * SS
    canvas_frame = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas_frame)

    ox = int(round((cx - strip_w / 2.0) * SS))
    oy = int(round((cy - strip_h / 2.0) * SS))
    draw.rectangle([ox, oy, ox + strip_w * SS, oy + strip_h * SS], fill=(12, 13, 15, 255))

    # 4 complete horizontal landscape photo windows stacked symmetrically around cy
    total_slots_h = 4 * ap_h + 3 * bar_h  # 560 px (sits right inside y=42..602 Safe Zone!)
    slots_top_y = (cy - total_slots_h / 2.0) * SS
    ax0 = ox + rail_w * SS
    ax1 = ax0 + ap_w * SS

    slot_rects_ss = []
    for i in range(4):
        sy0 = int(round(slots_top_y + i * (ap_h + bar_h) * SS))
        sy1 = sy0 + ap_h * SS
        draw.rectangle([ax0, sy0, ax1, sy1], fill=(0, 0, 0, 0))
        slot_rects_ss.append((ax0, sy0, ax1, sy1))

    # Continuous crisp white rounded-rect sprocket holes down both rails
    hole_w, hole_h, hole_r = 16 * SS, 14 * SS, 3 * SS
    pitch = 30 * SS
    left_hx = ox + (rail_w * SS) // 2
    right_hx = ox + (strip_w - rail_w / 2.0) * SS
    y_cursor = oy + 14 * SS
    while y_cursor < oy + strip_h * SS - 10 * SS:
        for hx in (left_hx, right_hx):
            draw_rounded_rect(
                draw,
                [hx - hole_w // 2, y_cursor - hole_h // 2, hx + hole_w // 2, y_cursor + hole_h // 2],
                hole_r,
                fill=(244, 241, 236, 242),
            )
        y_cursor += pitch

    rot_frame = canvas_frame.rotate(angle_ccw, resample=Image.BICUBIC, center=(cx * SS, cy * SS))
    rot_frame_ds = rot_frame.resize((W, HALF_H), Image.LANCZOS)
    rot_with_shadow = add_drop_shadow(rot_frame_ds, offset=(-4, 2), blur_px=10.0, opacity=95)
    # Clip cleanly to FRONT bounds (0,0,1022,644) and perforation right edge (552)
    clip_mask = Image.new("L", (W, HALF_H), 0)
    ImageDraw.Draw(clip_mask).rectangle([0, 0, PERF_X - 1, HALF_H], fill=255)
    final_ov = Image.new("RGBA", (W, HALF_H), (0, 0, 0, 0))
    final_ov.paste(rot_with_shadow, (0, 0), clip_mask)
    ov_box = save_tight_rgba(final_ov, ASSETS / "film_4photos_overlay.png")

    # 4 individual aperture masks (padded +3 px under solid black bars so zero seam leak)
    pad = 3 * SS
    slot_boxes = []
    for i, (sx0, sy0, sx1, sy1) in enumerate(slot_rects_ss, start=1):
        cm = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        ImageDraw.Draw(cm).rectangle([sx0 - pad, sy0 - pad, sx1 + pad, sy1 + pad], fill=(255, 255, 255, 255))
        rm = cm.rotate(angle_ccw, resample=Image.BICUBIC, center=(cx * SS, cy * SS))
        rm_ds = rm.resize((W, HALF_H), Image.LANCZOS)
        # Keep inside FRONT
        rm_clip = Image.new("RGBA", (W, HALF_H), (0, 0, 0, 0))
        rm_clip.paste(rm_ds, (0, 0), clip_mask)
        sb = save_tight_rgba(rm_clip, ASSETS / f"mask_4photos_slot{i}.png")
        slot_boxes.append(sb)

    return {
        "overlay_box": ov_box,
        "slot_boxes": slot_boxes,
        "angle_ccw": angle_ccw,
        "center": (cx, cy),
    }


def build_ticket_accents() -> dict:
    meta = {}

    def make_perf(color_rgb: Tuple[int, int, int], fname: str):
        im = Image.new("RGBA", (12 * SS, HALF_H * SS), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        dash = 15 * SS
        gap = 12 * SS
        lw = 4 * SS
        xc = 6 * SS
        y = 32 * SS
        while y < (HALF_H - 32) * SS:
            y2 = min(y + dash, (HALF_H - 32) * SS)
            dr.rectangle([xc - lw // 2, y, xc + lw // 2, y2], fill=(*color_rgb, 245))
            y += dash + gap
        im_ds = im.resize((12, HALF_H), Image.LANCZOS)
        box = save_tight_rgba(im_ds, ASSETS / fname)
        return (PERF_X - 6 + box[0], box[1])

    meta["perf_gold"] = make_perf((216, 180, 108), "perforation_gold.png")
    meta["perf_black"] = make_perf((26, 28, 32), "perforation_black.png")

    # Subtle semicircular tear notches at (PERF_X, 7) and (PERF_X, 637)
    def make_notches(color_rgba: Tuple[int, int, int, int], fname: str):
        im = Image.new("RGBA", (W * SS, HALF_H * SS), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        r = 16 * SS
        for ny in (7 * SS, 637 * SS):
            dr.ellipse([PERF_X * SS - r, ny - r, PERF_X * SS + r, ny + r], fill=color_rgba)
        im_ds = im.resize((W, HALF_H), Image.LANCZOS)
        box = save_tight_rgba(im_ds, ASSETS / fname)
        return (box[0], box[1])

    meta["notches_brown"] = make_notches((244, 236, 222, 230), "notches_brown.png")
    meta["notches_silver"] = make_notches((255, 255, 255, 230), "notches_silver.png")

    # Back hairline rule (x = 84..938, y = 796, thickness 3 px)
    hl_w, hl_h = 854, 3
    for color, fname, key in (
        ((216, 180, 108, 255), "back_hairline_gold.png", "hairline_gold"),
        ((22, 24, 28, 255), "back_hairline_black.png", "hairline_black"),
    ):
        hl = Image.new("RGBA", (hl_w, hl_h), color)
        hl.save(ASSETS / fname, "PNG", optimize=True)
        meta[key] = (84, 796)

    # Smooth hollow outline heart icon (2x supersampled)
    def make_heart(color_rgb: Tuple[int, int, int], fname: str):
        sz = 80 * SS
        im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        pts = []
        for deg in range(0, 361, 2):
            t = math.radians(deg)
            x = 16 * (math.sin(t) ** 3)
            y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            px = sz / 2.0 + x * 2.15 * SS
            py = sz / 2.0 - y * 2.15 * SS
            pts.append((px, py))
        dr.line(pts, fill=(*color_rgb, 255), width=int(round(3.1 * SS)), joint="curve")
        im_ds = im.resize((40, 40), Image.LANCZOS)
        box = save_tight_rgba(im_ds, ASSETS / fname)
        # Center on (918, 742)
        bw = box[2] - box[0]
        bh = box[3] - box[1]
        return (918 - bw // 2, 742 - bh // 2)

    meta["heart_gold"] = make_heart((197, 155, 78), "heart_gold.png")
    meta["heart_black"] = make_heart((22, 24, 28), "heart_black.png")

    return meta


def extract_demo_photos() -> None:
    """Extract clean borderless upright demo couple photos from approved mockups."""
    # 1. Brown 4-photo strip deskewed (-8.42 deg CW -> rotate +8.42 CCW? No, strip leans RIGHT at top so rotate +8.42 CCW? Let's test!)
    brown_im = Image.open(BROWN_MOCKUP).convert("RGB")
    # Center of strip in brown_mockup (1500x2000): at y=380 left=497 right=784 (cx=640.5); at y=900 left=420 right=707 (cx=563.5)
    # Wait: top (y=380) cx=640.5, bottom (y=900) cx=563.5 -> leaning RIGHT at top!
    # Rotating CCW (+8.42 deg) brings top-right LEFT -> vertical!
    rot_b = brown_im.rotate(8.42, resample=Image.BICUBIC, center=(602, 640))
    # Scan vertical band inside upright strip to find exact clean inner bounds of the 4 photos
    arr = np.asarray(rot_b)
    # Sample at y=600 inside strip to find inner edges between black rails
    row_s = arr[600, 460:740].sum(axis=1)
    bright_x = np.where(row_s > 110)[0] + 460
    gx = np.split(bright_x, np.where(np.diff(bright_x) > 6)[0] + 1)
    photo_x_runs = [(int(g[0]), int(g[-1])) for g in gx if len(g) > 100]
    if photo_x_runs:
        px0, px1 = photo_x_runs[0]
        px0 += 6
        px1 -= 6
    else:
        px0, px1 = 515, 690
    mid_x = (px0 + px1) // 2
    # Scan vertically to locate the 4 bright photo windows
    col_s = arr[300:980, mid_x].sum(axis=1)
    bright_y = np.where(col_s > 100)[0] + 300
    gy = np.split(bright_y, np.where(np.diff(bright_y) > 8)[0] + 1)
    y_runs = [(int(g[0]), int(g[-1])) for g in gy if len(g) > 70]
    # Also try a slightly offset column if one photo has a dark shirt in the middle
    if len(y_runs) < 4:
        col_s2 = arr[300:980, px0 + 25:px1 - 25].mean(axis=1).sum(axis=1)
        bright_y2 = np.where(col_s2 > 110)[0] + 300
        gy2 = np.split(bright_y2, np.where(np.diff(bright_y2) > 8)[0] + 1)
        y_runs = [(int(g[0]), int(g[-1])) for g in gy2 if len(g) > 70]

    print(f"[DEMO] Brown deskewed x={px0}..{px1}, detected {len(y_runs)} y runs: {y_runs}")
    if len(y_runs) >= 4:
        # Take the 4 runs closest to card interior (y=320..950)
        y_runs = [r for r in y_runs if r[1] > 320 and r[0] < 950][-4:]
        for idx, (y0, y1) in enumerate(y_runs, start=1):
            # Slot 1 sits near top card rounded edge — shave extra top margin to avoid white/black rim
            top_pad = 36 if idx == 1 else 8
            bot_pad = 8
            # Also shave slightly left/right inside frame bars
            crop = rot_b.crop((px0 + 6, y0 + top_pad, px1 - 6, y1 - bot_pad))
            crop.save(DEMOS / f"demo_brown_slot{idx}.png", "PNG", optimize=True)
    else:
        raise RuntimeError(f"Expected 4 photo slots in brown mockup, got {y_runs}")

    # 2. Clean background couple photo from brown mockup left zone (strictly LEFT of tilted strip, zero black rail!)
    # Extend smoothly across full 554x644 photo zone via soft feathered reflect-bokeh blend so there is ZERO white gap
    # when either 4_Photos_Film OR 1_Photo_Film is active!
    bg_clean = rot_b.crop((242, 340, 452, 915))
    # Resize height cleanly to 644 maintaining aspect (keeps couple faces nicely framed on the left)
    target_h = HALF_H
    scale_h = target_h / float(bg_clean.height)
    bg_left_w = int(round(bg_clean.width * scale_h))  # ~235 px
    bg_left = bg_clean.resize((bg_left_w, target_h), Image.LANCZOS)
    # Build full 556 x 644 canvas with soft golden-hour field tones extending smoothly rightward behind filmstrip
    full_w = PERF_X + 4
    arr_l = np.asarray(bg_left, dtype=np.float32)
    # Mirror-reflect & heavily blur right extension from the rightmost 110 px (warm sky + bokeh field, zero faces repeated)
    ext_w = full_w - bg_left_w
    right_strip = arr_l[:, -110:, :]
    # Build seamless tiled reflection
    ref_chunks = []
    cur = 0
    flip = True
    while cur < ext_w + 110:
        chunk = right_strip[:, ::-1, :] if flip else right_strip
        ref_chunks.append(chunk)
        cur += chunk.shape[1]
        flip = not flip
    ext_arr = np.concatenate(ref_chunks, axis=1)[:, :ext_w, :]
    # Darken slightly toward warm meadow/espresso bokeh on far right so foreground strip & perforation pop
    t_right = np.linspace(0.0, 1.0, ext_w, dtype=np.float32)[None, :, None]
    warm_shadow = np.array([58.0, 44.0, 32.0], dtype=np.float32)[None, None, :]
    ext_arr = ext_arr * (1.0 - 0.55 * t_right) + warm_shadow * (0.55 * t_right)

    combined = np.concatenate([arr_l, ext_arr], axis=1)
    combined_img = Image.fromarray(np.clip(combined, 0, 255).astype(np.uint8), mode="RGB")
    # Apply extra smooth blur strictly on the right extension seamlessly across x=bg_left_w-28..full_w
    blurred_ext = combined_img.filter(ImageFilter.GaussianBlur(18.0))
    blend_mask = np.zeros((target_h, full_w), dtype=np.float32)
    bx0, bx1 = max(0, bg_left_w - 30), min(full_w, bg_left_w + 45)
    blend_mask[:, bx1:] = 255.0
    for x in range(bx0, bx1):
        u = (x - bx0) / max(1.0, float(bx1 - bx0))
        blend_mask[:, x] = 255.0 * (0.5 - 0.5 * math.cos(math.pi * u))
    final_bg = Image.composite(blurred_ext, combined_img, Image.fromarray(blend_mask.astype(np.uint8), mode="L"))
    final_bg.save(DEMOS / "demo_brown_bg.png", "PNG", optimize=True)

    # 3. Clean Brown 1-photo portrait from diagonal_01_1photo_brown.png (properly deskewed inner crop), fallback slot2
    if BROWN_1PHOTO_REF.is_file():
        b1 = Image.open(BROWN_1PHOTO_REF).convert("RGB")
        rot1 = b1.rotate(-6.8, resample=Image.BICUBIC, center=(368, 396))
        # Crop strictly inside inner black bars (verified visually)
        b1_crop = rot1.crop((324, 306, 444, 466))
        # Extra safety check: if any dark border corner sneaks in, use clean slot3 portrait
        b1_arr = np.asarray(b1_crop)
        if b1_arr[:6, :].mean() < 40 or b1_arr[:, :6].mean() < 40:
            Image.open(DEMOS / "demo_brown_slot3.png").save(DEMOS / "demo_brown_1photo.png", "PNG")
        else:
            b1_crop.save(DEMOS / "demo_brown_1photo.png", "PNG", optimize=True)
    else:
        Image.open(DEMOS / "demo_brown_slot3.png").save(DEMOS / "demo_brown_1photo.png", "PNG")

    # 4. Silver 1-photo B&W portrait deskewed from SILVER_MOCKUP
    sil_im = Image.open(SILVER_MOCKUP).convert("RGB")
    # Frame sits roughly x=259..712, y=377..816 (center ~486, 596), tilted CCW ~7 deg -> rotate CW (-7 deg) to upright
    best_crop = None
    for test_ang in (-6.8, -7.2, -6.2):
        rs = sil_im.rotate(test_ang, resample=Image.BICUBIC, center=(486, 596))
        as_arr = np.asarray(rs)
        # Scan horizontal midline for bright interior between black rails
        r_mid = as_arr[596, 260:710].sum(axis=1)
        bxs = np.where(r_mid > 100)[0] + 260
        gxs = np.split(bxs, np.where(np.diff(bxs) > 6)[0] + 1)
        runs_x = [(int(g[0]), int(g[-1])) for g in gxs if len(g) > 180]
        if runs_x:
            sx0, sx1 = runs_x[0]
            # Scan vertical midline
            c_mid = as_arr[360:830, (sx0 + sx1) // 2].mean(axis=1).sum(axis=0)
            col_vals = as_arr[360:830, sx0 + 30:sx1 - 30].mean(axis=1).sum(axis=1)
            bys = np.where(col_vals > 100)[0] + 360
            gys = np.split(bys, np.where(np.diff(bys) > 6)[0] + 1)
            runs_y = [(int(g[0]), int(g[-1])) for g in gys if len(g) > 180]
            if runs_y:
                sy0, sy1 = runs_y[0]
                best_crop = (rs, sx0 + 8, sy0 + 8, sx1 - 8, sy1 - 8, test_ang)
                break
    if best_crop is None:
        rs = sil_im.rotate(-6.8, resample=Image.BICUBIC, center=(486, 596))
        best_crop = (rs, 338, 430, 636, 756, -6.8)
    rs, sx0, sy0, sx1, sy1, ang_used = best_crop
    print(f"[DEMO] Silver 1-photo deskewed (rot={ang_used}): ({sx0},{sy0})->({sx1},{sy1})")
    rs.crop((sx0, sy0, sx1, sy1)).save(DEMOS / "demo_silver_1photo.png", "PNG", optimize=True)


def write_jsxinc_manifest(bg_meta: dict, bg_mask_box: tuple, f1: dict, f4: dict, acc: dict) -> None:
    lines = [
        "// Auto-generated by prepare_movie_ticket_assets.py — DO NOT EDIT MANUALLY",
        "var TICKET_MANIFEST = {",
        f"  canvasW: {W}, canvasH: {H}, halfH: {HALF_H}, perfX: {PERF_X},",
        f"  bgBrownStub: [{bg_meta['bg_brown_stub'][0]}, {bg_meta['bg_brown_stub'][1]}],",
        f"  bgBrownPhotoBase: [{bg_meta['bg_brown_photo_base'][0]}, {bg_meta['bg_brown_photo_base'][1]}],",
        f"  bgCreamBack: [{bg_meta['bg_cream_back'][0]}, {bg_meta['bg_cream_back'][1]}],",
        f"  bgSilverFullFront: [{bg_meta['bg_silver_full_front'][0]}, {bg_meta['bg_silver_full_front'][1]}],",
        f"  bgSilverStub: [{bg_meta['bg_silver_stub'][0]}, {bg_meta['bg_silver_stub'][1]}],",
        f"  bgSilverBack: [{bg_meta['bg_silver_back'][0]}, {bg_meta['bg_silver_back'][1]}],",
        f"  bgPhotoMask: [{bg_mask_box[0]}, {bg_mask_box[1]}, {bg_mask_box[2]}, {bg_mask_box[3]}],",
        f"  film1Overlay: [{f1['overlay_box'][0]}, {f1['overlay_box'][1]}],",
        f"  film1Slot: [{f1['slot1_box'][0]}, {f1['slot1_box'][1]}, {f1['slot1_box'][2]}, {f1['slot1_box'][3]}],",
        f"  film4Overlay: [{f4['overlay_box'][0]}, {f4['overlay_box'][1]}],",
        "  film4Slots: [",
    ]
    for i, sb in enumerate(f4["slot_boxes"]):
        comma = "," if i < len(f4["slot_boxes"]) - 1 else ""
        lines.append(f"    [{sb[0]}, {sb[1]}, {sb[2]}, {sb[3]}]{comma}")
    lines += [
        "  ],",
        f"  perfGold: [{acc['perf_gold'][0]}, {acc['perf_gold'][1]}],",
        f"  perfBlack: [{acc['perf_black'][0]}, {acc['perf_black'][1]}],",
        f"  notchesBrown: [{acc['notches_brown'][0]}, {acc['notches_brown'][1]}],",
        f"  notchesSilver: [{acc['notches_silver'][0]}, {acc['notches_silver'][1]}],",
        f"  hairlineGold: [{acc['hairline_gold'][0]}, {acc['hairline_gold'][1]}],",
        f"  hairlineBlack: [{acc['hairline_black'][0]}, {acc['hairline_black'][1]}],",
        f"  heartGold: [{acc['heart_gold'][0]}, {acc['heart_gold'][1]}],",
        f"  heartBlack: [{acc['heart_black'][0]}, {acc['heart_black'][1]}]",
        "};",
    ]
    (ASSETS / "ticket_manifest.jsxinc").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    print("[1/5] Building brushed-metal & parchment surfaces...")
    bg_meta = build_bg_surfaces()
    print("[2/5] Building soft-brush feathered BG photo mask...")
    bg_mask_box = build_bg_photo_mask()
    print("[3/5] Building tilted 1-photo & diagonal 4-photo 35mm filmstrips...")
    f1 = build_1photo_filmstrip()
    f4 = build_4photos_filmstrip()
    print("[4/5] Building perforations, notches, hairlines & hearts...")
    acc = build_ticket_accents()
    print("[5/5] Extracting clean upright demo photos...")
    extract_demo_photos()
    write_jsxinc_manifest(bg_meta, bg_mask_box, f1, f4, acc)
    print(f"[DONE] Assets + ticket_manifest.jsxinc saved to {ASSETS}")


if __name__ == "__main__":
    main()
