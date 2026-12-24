#!/usr/bin/env python3
"""Prepare die-cut-clipped full-bleed assets & ES3 manifest for all 6 matched color editions.

Extracts exact pixel-accurate FRONT & BACK purple rounded-corner interior masks directly from
`assets/guides_overlay.png` (Printway 1022x1288 @ 300 DPI) so ZERO pixels ever overflow outside
the template's purple die-cut boundary (area outside the rounded cards is 100% transparent).

6 Matched Front <-> Back Editions:
  1. Burgundy <-> Cream:      Front Deep Burgundy (#8E1728) stub + Cream ink   <-> Back Cream (#F6EFE2) + Burgundy (#7B1826) ink
  2. Brown <-> Gold/Cream:    Front Espresso (#342016) stub + Gold/Cream ink   <-> Back Cream (#F5EDE0) + Espresso (#342016) ink
  3. Black <-> Silver:        Front Obsidian (#15171A) stub + Silver/White     <-> Back Brushed Silver (#E3E6EA) + Black (#14161A) ink
  4. White <-> Black:         Front Matte White (#FAF9F6) stub + Black/Gray    <-> Back Obsidian (#15171A) + White (#F5F6F8) ink
  5. Silver <-> Black:        Front Brushed Silver (#E3E6EA) stub + Black/Gray <-> Back Obsidian (#15171A) + Silver (#D4DBE3) ink
  6. Cream <-> Gold/Brown:    Front Warm Cream (#F4ECDE) stub + Antique Gold (#A87E34) / Espresso (#342016) ink <-> Back Brushed Espresso (#342016) + Warm Cream (#F7F1E5) ink & Gold (#D8B46C) accents
"""

from __future__ import annotations

import math
from collections import deque
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image, ImageDraw

W, H = 1022, 1288
HALF_H = 644
PERF_X = 552
GUTTER = 6
SS = 2

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
FB_DIR = ASSETS / "full_bleed"
CONCEPT_01 = HERE.parent / "02_concepts" / "concept_01.png"


def make_brushed_metal(
    width: int,
    height: int,
    base_rgb: Tuple[int, int, int],
    grain_amp: float = 2.8,
    sheen_amp: float = 11.0,
    seed: int = 42,
    micro_noise: float = 1.2,
    fold_shadow: bool = False,
) -> Image.Image:
    """Create realistic horizontal brushed metal / satin enamel texture."""
    rng = np.random.default_rng(seed)
    base = np.zeros((height, width, 3), dtype=np.float32)
    base[..., 0], base[..., 1], base[..., 2] = base_rgb

    row_noise = rng.normal(0.0, grain_amp, size=(height, 1)).astype(np.float32)
    streak = rng.normal(0.0, grain_amp * 0.55, size=(height, max(8, width // 18))).astype(np.float32)
    streak_img = Image.fromarray(np.clip(streak * 8 + 128, 0, 255).astype(np.uint8), mode="L")
    streak_img = streak_img.resize((width, height), Image.BICUBIC)
    streak_f = (np.asarray(streak_img, dtype=np.float32) - 128.0) / 8.0

    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    u = xx / max(1.0, width - 1.0)
    v = yy / max(1.0, height - 1.0)
    sheen = sheen_amp * (0.55 * (1.0 - np.abs(u * 0.8 + v * 0.6 - 0.65) * 1.45))

    fine = rng.normal(0.0, micro_noise, size=(height, width)).astype(np.float32)
    out = base + (row_noise + streak_f + sheen + fine)[..., None]

    if fold_shadow:
        fold_x = np.clip(np.arange(width, dtype=np.float32) / 34.0, 0.0, 1.0)
        out *= (0.82 + 0.18 * fold_x)[None, :, None]

    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGB")


def make_matte_parchment(width: int, height: int, base_rgb: Tuple[int, int, int], seed: int = 88) -> Image.Image:
    rng = np.random.default_rng(seed)
    base = np.zeros((height, width, 3), dtype=np.float32)
    base[..., 0], base[..., 1], base[..., 2] = base_rgb
    fine = rng.normal(0.0, 1.7, size=(height, width, 1)).astype(np.float32)
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    u = (xx / max(1.0, width - 1.0)) - 0.45
    v = (yy / max(1.0, height - 1.0)) - 0.35
    vig = -5.0 * (u * u + v * v)
    out = np.clip(base + fine + vig[..., None], 0, 255).astype(np.uint8)
    return Image.fromarray(out, mode="RGB")


def extract_diecut_interior(guides_rgba: np.ndarray, y0: int, y1: int, seed_xy: Tuple[int, int]) -> np.ndarray:
    """Flood-fill strictly INSIDE the purple die-cut stroke (excluding the purple stroke itself)."""
    sub = guides_rgba[y0:y1]
    r, g, b, a = sub[..., 0], sub[..., 1], sub[..., 2], sub[..., 3]
    barrier = (a > 100) & (r > 120) & (b > 120) & (g < 120)
    sh, sw = barrier.shape
    sx, sy = seed_xy[0], seed_xy[1] - y0
    if barrier[sy, sx]:
        raise RuntimeError(f"Seed ({sx}, {sy}) hit purple barrier!")

    visited = np.zeros((sh, sw), dtype=bool)
    q: deque[Tuple[int, int]] = deque([(sy, sx)])
    visited[sy, sx] = True
    while q:
        cy, cx = q.popleft()
        if cy > 0 and not visited[cy - 1, cx] and not barrier[cy - 1, cx]:
            visited[cy - 1, cx] = True
            q.append((cy - 1, cx))
        if cy + 1 < sh and not visited[cy + 1, cx] and not barrier[cy + 1, cx]:
            visited[cy + 1, cx] = True
            q.append((cy + 1, cx))
        if cx > 0 and not visited[cy, cx - 1] and not barrier[cy, cx - 1]:
            visited[cy, cx - 1] = True
            q.append((cy, cx - 1))
        if cx + 1 < sw and not visited[cy, cx + 1] and not barrier[cy, cx + 1]:
            visited[cy, cx + 1] = True
            q.append((cy, cx + 1))

    if visited[0, :].any() or visited[-1, :].any() or visited[:, 0].any() or visited[:, -1].any():
        raise RuntimeError(f"Flood-fill leaked to canvas edge in y={y0}..{y1}!")

    full_mask = np.zeros((H, W), dtype=np.uint8)
    full_mask[y0:y1] = visited.astype(np.uint8) * 255
    return full_mask


def save_tight_rgba(rgba_arr: np.ndarray, out_path: Path) -> Tuple[int, int, int, int]:
    im = Image.fromarray(rgba_arr, mode="RGBA")
    bbox = im.getbbox()
    if bbox is None:
        raise RuntimeError(f"Empty RGBA asset generated for {out_path.name}")
    im.crop(bbox).save(out_path, "PNG", optimize=True)
    return bbox


def mask_image_surface(src_img: Image.Image, place_xy: Tuple[int, int], clip_mask: np.ndarray, x_min: int = 0, x_max: int = W) -> np.ndarray:
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.paste(src_img.convert("RGBA"), place_xy)
    arr = np.array(canvas, dtype=np.uint8)
    allow = clip_mask.copy()
    if x_min > 0:
        allow[:, :x_min] = 0
    if x_max < W:
        allow[:, x_max:] = 0
    arr[..., 3] = ((arr[..., 3].astype(np.uint16) * allow.astype(np.uint16)) // 255).astype(np.uint8)
    return arr


def mask_full_surface(src_path: Path, place_xy: Tuple[int, int], clip_mask: np.ndarray, x_min: int = 0, x_max: int = W) -> np.ndarray:
    return mask_image_surface(Image.open(src_path), place_xy, clip_mask, x_min=x_min, x_max=x_max)


def build_clipped_mask_rgba(clip_mask: np.ndarray, x0: int, y0: int, x1: int, y1: int) -> np.ndarray:
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    arr[y0:y1, x0:x1, :3] = 255
    arr[y0:y1, x0:x1, 3] = clip_mask[y0:y1, x0:x1]
    return arr


def build_clipped_color_rgba(rgb: Tuple[int, int, int], clip_mask: np.ndarray, x0: int, y0: int, x1: int, y1: int) -> np.ndarray:
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    arr[y0:y1, x0:x1, 0] = rgb[0]
    arr[y0:y1, x0:x1, 1] = rgb[1]
    arr[y0:y1, x0:x1, 2] = rgb[2]
    arr[y0:y1, x0:x1, 3] = clip_mask[y0:y1, x0:x1]
    return arr


def build_inward_notches(color_rgba: Tuple[int, int, int, int], fy0: int, fy1: int, front_mask: np.ndarray, out_path: Path) -> Tuple[int, int, int, int]:
    im = Image.new("RGBA", (W * SS, HALF_H * SS), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    r = 14 * SS
    for ny in (fy0 * SS, fy1 * SS):
        dr.ellipse([PERF_X * SS - r, ny - r, PERF_X * SS + r, ny + r], fill=color_rgba)
    im_ds = np.array(im.resize((W, HALF_H), Image.LANCZOS), dtype=np.uint8)
    full = np.zeros((H, W, 4), dtype=np.uint8)
    full[:HALF_H] = im_ds
    full[..., 3] = ((full[..., 3].astype(np.uint16) * front_mask.astype(np.uint16)) // 255).astype(np.uint8)
    return save_tight_rgba(full, out_path)


def build_perforation(color_rgb: Tuple[int, int, int], out_path: Path) -> Tuple[int, int]:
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
    box = im_ds.getbbox()
    im_ds.crop(box).save(out_path, "PNG", optimize=True)
    return (PERF_X - 6 + box[0], box[1])


def build_heart_icon(color_rgb: Tuple[int, int, int], out_path: Path) -> Tuple[int, int]:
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
    box = im_ds.getbbox()
    cropped = im_ds.crop(box)
    cropped.save(out_path, "PNG", optimize=True)
    return (918 - cropped.width // 2, 742 - cropped.height // 2)


def main() -> None:
    FB_DIR.mkdir(parents=True, exist_ok=True)
    guides = np.array(Image.open(ASSETS / "guides_overlay.png").convert("RGBA"))

    # 1. Exact pixel-accurate purple die-cut interiors
    front_mask = extract_diecut_interior(guides, 0, HALF_H, seed_xy=(511, 322))
    back_mask = extract_diecut_interior(guides, HALF_H, H, seed_xy=(511, 966))

    f_ys, f_xs = np.where(front_mask > 0)
    b_ys, b_xs = np.where(back_mask > 0)
    fx0, fy0, fx1, fy1 = int(f_xs.min()), int(f_ys.min()), int(f_xs.max()) + 1, int(f_ys.max()) + 1
    bx0, by0, bx1, by1 = int(b_xs.min()), int(b_ys.min()), int(b_xs.max()) + 1, int(b_ys.max()) + 1
    f_area = int((front_mask > 0).sum())
    b_area = int((back_mask > 0).sum())
    print(f"[DIECUT] FRONT interior: [{fx0}, {fy0}, {fx1}, {fy1}] ({fx1 - fx0}x{fy1 - fy0}), area={f_area}")
    print(f"[DIECUT] BACK  interior: [{bx0}, {by0}, {bx1}, {by1}] ({bx1 - bx0}x{by1 - by0}), area={b_area}")
    assert 590000 < f_area < 640000 and 590000 < b_area < 640000, "Unexpected die-cut mask area!"

    Image.fromarray(front_mask, mode="L").save(FB_DIR / "front_diecut_mask.png", "PNG", optimize=True)
    Image.fromarray(back_mask, mode="L").save(FB_DIR / "back_diecut_mask.png", "PNG", optimize=True)

    # 2. Clipped full-bleed photo masks (left half: x = fx0..PERF_X, y = fy0..fy1)
    s1_box = save_tight_rgba(
        build_clipped_mask_rgba(front_mask, fx0, fy0, PERF_X, fy1),
        FB_DIR / "mask_fb_1photo.png",
    )
    left_w = PERF_X - fx0
    left_h = fy1 - fy0
    tw = (left_w - GUTTER) // 2
    th = (left_h - GUTTER) // 2
    raw_slots = [
        ("mask_fb_4photos_tl.png", fx0, fy0, fx0 + tw, fy0 + th),
        ("mask_fb_4photos_tr.png", fx0 + tw + GUTTER, fy0, PERF_X, fy0 + th),
        ("mask_fb_4photos_bl.png", fx0, fy0 + th + GUTTER, fx0 + tw, fy1),
        ("mask_fb_4photos_br.png", fx0 + tw + GUTTER, fy0 + th + GUTTER, PERF_X, fy1),
    ]
    slot_boxes = []
    for fname, x0, y0, x1, y1 in raw_slots:
        bb = save_tight_rgba(build_clipped_mask_rgba(front_mask, x0, y0, x1, y1), FB_DIR / fname)
        slot_boxes.append((fname, bb[0], bb[1], bb[2], bb[3]))

    # 3. Gutter backing layers (clipped to FRONT die-cut)
    gc_box = save_tight_rgba(
        build_clipped_color_rgba((242, 234, 224), front_mask, fx0, fy0, PERF_X, fy1),
        FB_DIR / "gutter_2x2_cream.png",
    )
    gs_box = save_tight_rgba(
        build_clipped_color_rgba((227, 230, 234), front_mask, fx0, fy0, PERF_X, fy1),
        FB_DIR / "gutter_2x2_silver.png",
    )
    gb_box = save_tight_rgba(
        build_clipped_color_rgba((246, 239, 226), front_mask, fx0, fy0, PERF_X, fy1),
        FB_DIR / "gutter_2x2_burgundy_cream.png",
    )

    # 4. Brown <-> Cream Edition (existing textures clipped to die-cut)
    br_stub_box = save_tight_rgba(
        mask_full_surface(ASSETS / "bg_brown_stub_front.png", (PERF_X, 0), front_mask, x_min=PERF_X, x_max=W),
        FB_DIR / "bg_brown_stub_fb.png",
    )
    br_base_box = save_tight_rgba(
        mask_full_surface(ASSETS / "bg_brown_photo_base.png", (0, 0), front_mask, x_min=0, x_max=PERF_X),
        FB_DIR / "bg_brown_photo_base_fb.png",
    )
    cr_back_box = save_tight_rgba(
        mask_full_surface(ASSETS / "bg_cream_back.png", (0, HALF_H), back_mask),
        FB_DIR / "bg_cream_back_fb.png",
    )
    nb_box = build_inward_notches((244, 236, 222, 235), fy0, fy1, front_mask, FB_DIR / "notches_brown_fb.png")

    # 5. Burgundy (#8E1728) <-> Warm Cream (#F6EFE2) Edition (Seller's original "cái hồng/đỏ đô kia")
    burg_stub_img = make_brushed_metal(W - PERF_X, HALF_H, (142, 23, 40), grain_amp=2.6, sheen_amp=12.0, seed=51, fold_shadow=True)
    burg_stub_box = save_tight_rgba(
        mask_image_surface(burg_stub_img, (PERF_X, 0), front_mask, x_min=PERF_X, x_max=W),
        FB_DIR / "bg_burgundy_stub_fb.png",
    )
    burg_base_img = make_brushed_metal(PERF_X, HALF_H, (110, 17, 31), grain_amp=1.5, sheen_amp=4.0, seed=52)
    burg_base_box = save_tight_rgba(
        mask_image_surface(burg_base_img, (0, 0), front_mask, x_min=0, x_max=PERF_X),
        FB_DIR / "bg_burgundy_photo_base_fb.png",
    )
    burg_back_img = make_matte_parchment(W, HALF_H, (246, 239, 226), seed=53)
    burg_back_box = save_tight_rgba(
        mask_image_surface(burg_back_img, (0, HALF_H), back_mask),
        FB_DIR / "bg_burgundy_cream_back_fb.png",
    )
    perf_cream_pos = build_perforation((246, 239, 226), FB_DIR / "perforation_cream_fb.png")
    nc_box = build_inward_notches((246, 239, 226, 240), fy0, fy1, front_mask, FB_DIR / "notches_cream_fb.png")
    Image.new("RGBA", (854, 3), (123, 24, 38, 255)).save(FB_DIR / "back_hairline_burgundy.png", "PNG", optimize=True)
    heart_burg_pos = build_heart_icon((123, 24, 38), FB_DIR / "heart_burgundy.png")

    # 6. Black Obsidian (#15171A) <-> Brushed Silver (#E3E6EA) Edition (Seller's matched flip!)
    blk_stub_img = make_brushed_metal(W - PERF_X, HALF_H, (21, 23, 26), grain_amp=2.6, sheen_amp=10.0, seed=61, fold_shadow=True)
    blk_stub_box = save_tight_rgba(
        mask_image_surface(blk_stub_img, (PERF_X, 0), front_mask, x_min=PERF_X, x_max=W),
        FB_DIR / "bg_black_stub_fb.png",
    )
    blk_base_img = make_brushed_metal(PERF_X, HALF_H, (21, 23, 26), grain_amp=1.5, sheen_amp=3.5, seed=62)
    blk_base_box = save_tight_rgba(
        mask_image_surface(blk_base_img, (0, 0), front_mask, x_min=0, x_max=PERF_X),
        FB_DIR / "bg_black_photo_base_fb.png",
    )
    blk_back_img = make_brushed_metal(W, HALF_H, (21, 23, 26), grain_amp=2.6, sheen_amp=10.0, seed=65)
    blk_back_box = save_tight_rgba(
        mask_image_surface(blk_back_img, (0, HALF_H), back_mask),
        FB_DIR / "bg_black_back_fb.png",
    )
    si_stub_box = save_tight_rgba(
        mask_full_surface(ASSETS / "bg_silver_stub_front.png", (PERF_X, 0), front_mask, x_min=PERF_X, x_max=W),
        FB_DIR / "bg_silver_stub_fb.png",
    )
    si_base_box = save_tight_rgba(
        mask_full_surface(ASSETS / "bg_silver_full_front.png", (0, 0), front_mask, x_min=0, x_max=PERF_X),
        FB_DIR / "bg_silver_photo_base_fb.png",
    )
    si_back_box = save_tight_rgba(
        mask_full_surface(ASSETS / "bg_silver_back.png", (0, HALF_H), back_mask),
        FB_DIR / "bg_silver_back_fb.png",
    )
    perf_silver_pos = build_perforation((197, 203, 211), FB_DIR / "perforation_silver_fb.png")
    ns_box = build_inward_notches((227, 230, 234, 240), fy0, fy1, front_mask, FB_DIR / "notches_silver_fb.png")
    nd_box = build_inward_notches((34, 37, 42, 235), fy0, fy1, front_mask, FB_DIR / "notches_dark_fb.png")

    # 6b. White (#FAF9F6) Edition + Silver/White dark-back accents
    wht_stub_img = make_matte_parchment(W - PERF_X, HALF_H, (250, 249, 246), seed=71)
    ws_arr = np.asarray(wht_stub_img, dtype=np.float32)
    fx = np.clip(np.arange(W - PERF_X, dtype=np.float32) / 28.0, 0.0, 1.0)
    ws_arr *= (0.95 + 0.05 * fx)[None, :, None]
    wht_stub_img = Image.fromarray(np.clip(ws_arr, 0, 255).astype(np.uint8), mode="RGB")
    wht_stub_box = save_tight_rgba(
        mask_image_surface(wht_stub_img, (PERF_X, 0), front_mask, x_min=PERF_X, x_max=W),
        FB_DIR / "bg_white_stub_fb.png",
    )
    wht_base_img = make_matte_parchment(PERF_X, HALF_H, (250, 249, 246), seed=72)
    wht_base_box = save_tight_rgba(
        mask_image_surface(wht_base_img, (0, 0), front_mask, x_min=0, x_max=PERF_X),
        FB_DIR / "bg_white_photo_base_fb.png",
    )
    gw_box = save_tight_rgba(
        build_clipped_color_rgba((250, 249, 246), front_mask, fx0, fy0, PERF_X, fy1),
        FB_DIR / "gutter_2x2_white.png",
    )
    Image.new("RGBA", (854, 3), (245, 246, 248, 255)).save(FB_DIR / "back_hairline_white.png", "PNG", optimize=True)
    heart_white_pos = build_heart_icon((245, 246, 248), FB_DIR / "heart_white.png")
    Image.new("RGBA", (854, 3), (197, 203, 211, 255)).save(FB_DIR / "back_hairline_silver.png", "PNG", optimize=True)
    heart_silver_pos = build_heart_icon((197, 203, 211), FB_DIR / "heart_silver.png")

    # 6c. Cream (#F4ECDE) <-> Gold/Brown (#342016) Edition (exact Front <-> Back inversion of 02_BrownGoldCream)
    cr_stub_img = make_matte_parchment(W - PERF_X, HALF_H, (244, 236, 222), seed=81)
    cs_arr = np.asarray(cr_stub_img, dtype=np.float32)
    cfx = np.clip(np.arange(W - PERF_X, dtype=np.float32) / 28.0, 0.0, 1.0)
    cs_arr *= (0.95 + 0.05 * cfx)[None, :, None]
    cr_stub_img = Image.fromarray(np.clip(cs_arr, 0, 255).astype(np.uint8), mode="RGB")
    cr_stub_box = save_tight_rgba(
        mask_image_surface(cr_stub_img, (PERF_X, 0), front_mask, x_min=PERF_X, x_max=W),
        FB_DIR / "bg_cream_stub_fb.png",
    )
    cr_base_img = make_matte_parchment(PERF_X, HALF_H, (244, 236, 222), seed=82)
    cr_base_box = save_tight_rgba(
        mask_image_surface(cr_base_img, (0, 0), front_mask, x_min=0, x_max=PERF_X),
        FB_DIR / "bg_cream_photo_base_fb.png",
    )
    br_back_img = make_brushed_metal(W, HALF_H, (52, 32, 22), grain_amp=2.6, sheen_amp=12.0, seed=83)
    br_back_box = save_tight_rgba(
        mask_image_surface(br_back_img, (0, HALF_H), back_mask),
        FB_DIR / "bg_brown_back_fb.png",
    )
    perf_antique_gold_pos = build_perforation((168, 126, 52), FB_DIR / "perforation_antique_gold_fb.png")
    ne_box = build_inward_notches((52, 32, 22, 235), fy0, fy1, front_mask, FB_DIR / "notches_espresso_fb.png")
    Image.new("RGBA", (854, 3), (216, 180, 108, 255)).save(FB_DIR / "back_hairline_gold_bright.png", "PNG", optimize=True)
    heart_gold_bright_pos = build_heart_icon((216, 180, 108), FB_DIR / "heart_gold_bright.png")

    # 7. Corner-free interior crop of Brown 1-photo from concept_01.png
    c1 = Image.open(CONCEPT_01).convert("RGB")
    c1.crop((162, 202, 456, 536)).save(FB_DIR / "demo_fb_brown_1photo.png", "PNG", optimize=True)

    # 8. Write ES3 manifest
    lines = [
        "// Auto-generated by prepare_fullbleed_assets.py — DO NOT EDIT MANUALLY",
        "var FULLBLEED_MANIFEST = {",
        f"  frontInterior: [{fx0}, {fy0}, {fx1}, {fy1}],",
        f"  backInterior: [{bx0}, {by0}, {bx1}, {by1}],",
        f"  slot1Full: [{s1_box[0]}, {s1_box[1]}, {s1_box[2]}, {s1_box[3]}],",
        f"  gutterCreamPos: [{gc_box[0]}, {gc_box[1]}],",
        f"  gutterSilverPos: [{gs_box[0]}, {gs_box[1]}],",
        f"  gutterBurgundyPos: [{gb_box[0]}, {gb_box[1]}],",
        f"  brownStubPos: [{br_stub_box[0]}, {br_stub_box[1]}],",
        f"  brownPhotoBasePos: [{br_base_box[0]}, {br_base_box[1]}],",
        f"  creamBackPos: [{cr_back_box[0]}, {cr_back_box[1]}],",
        f"  notchesBrownPos: [{nb_box[0]}, {nb_box[1]}],",
        f"  burgundyStubPos: [{burg_stub_box[0]}, {burg_stub_box[1]}],",
        f"  burgundyPhotoBasePos: [{burg_base_box[0]}, {burg_base_box[1]}],",
        f"  burgundyCreamBackPos: [{burg_back_box[0]}, {burg_back_box[1]}],",
        f"  perfCreamPos: [{perf_cream_pos[0]}, {perf_cream_pos[1]}],",
        f"  notchesCreamPos: [{nc_box[0]}, {nc_box[1]}],",
        "  hairlineBurgundyPos: [84, 796],",
        f"  heartBurgundyPos: [{heart_burg_pos[0]}, {heart_burg_pos[1]}],",
        f"  blackStubPos: [{blk_stub_box[0]}, {blk_stub_box[1]}],",
        f"  blackPhotoBasePos: [{blk_base_box[0]}, {blk_base_box[1]}],",
        f"  blackBackPos: [{blk_back_box[0]}, {blk_back_box[1]}],",
        f"  silverStubPos: [{si_stub_box[0]}, {si_stub_box[1]}],",
        f"  silverPhotoBasePos: [{si_base_box[0]}, {si_base_box[1]}],",
        f"  silverBackPos: [{si_back_box[0]}, {si_back_box[1]}],",
        f"  perfSilverPos: [{perf_silver_pos[0]}, {perf_silver_pos[1]}],",
        f"  notchesSilverPos: [{ns_box[0]}, {ns_box[1]}],",
        f"  notchesDarkPos: [{nd_box[0]}, {nd_box[1]}],",
        f"  whiteStubPos: [{wht_stub_box[0]}, {wht_stub_box[1]}],",
        f"  whitePhotoBasePos: [{wht_base_box[0]}, {wht_base_box[1]}],",
        f"  gutterWhitePos: [{gw_box[0]}, {gw_box[1]}],",
        "  hairlineWhitePos: [84, 796],",
        f"  heartWhitePos: [{heart_white_pos[0]}, {heart_white_pos[1]}],",
        "  hairlineSilverPos: [84, 796],",
        f"  heartSilverPos: [{heart_silver_pos[0]}, {heart_silver_pos[1]}],",
        f"  creamStubPos: [{cr_stub_box[0]}, {cr_stub_box[1]}],",
        f"  creamPhotoBasePos: [{cr_base_box[0]}, {cr_base_box[1]}],",
        f"  brownBackPos: [{br_back_box[0]}, {br_back_box[1]}],",
        f"  perfAntiqueGoldPos: [{perf_antique_gold_pos[0]}, {perf_antique_gold_pos[1]}],",
        f"  notchesEspressoPos: [{ne_box[0]}, {ne_box[1]}],",
        "  hairlineGoldBrightPos: [84, 796],",
        f"  heartGoldBrightPos: [{heart_gold_bright_pos[0]}, {heart_gold_bright_pos[1]}],",
        "  grid4: [",
    ]
    for i, (fname, x0, y0, x1, y1) in enumerate(slot_boxes):
        comma = "," if i < len(slot_boxes) - 1 else ""
        lines.append(f'    {{ file: "{fname}", box: [{x0}, {y0}, {x1}, {y1}] }}{comma}')
    lines += [
        "  ]",
        "};",
    ]
    (FB_DIR / "fullbleed_manifest.jsxinc").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[DONE] Saved 6-edition die-cut-clipped full-bleed assets to {FB_DIR}")


if __name__ == "__main__":
    main()
