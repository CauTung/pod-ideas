#!/usr/bin/env python3
"""Photorealistic 1600x1600 PNG mockup compositor for D:\\Con Quạ\\Mẫu 21 (bg1..bg3).

Pipeline:
  1. Reads D:\\Con Quạ\\Mẫu 21\\bg1.png..bg3.png (1022x1288 RGBA, read-only).
  2. Crops exact Printway FRONT [11, 10, 1010, 634] and BACK [11, 654, 1010, 1278]
     preserving exact rounded transparent die-cut corners.
  3. Automatically renders mockups for every available clean backdrop plate in ./scenes/:
       - scene_01_sage_stars.*  -> *_mockup_01_sage_stars.png
       - scene_02_pink_fur.*    -> *_mockup_02_pink_fur.png
       - scene_03_sage_wallet.* -> *_mockup_03_sage_wallet.png (pre-wired hook)
       - scene_04_sage_cozy.*   -> *_mockup_04_sage_cozy.png   (pre-wired hook)
  4. Renders metallic rim highlight, diagonal specular sheen, and 3-layer soft drop shadow
     on plush fleece/fur (plus subtle organic fur-strand rim overlap for Scene 02).
  5. Writes 1600x1600 PNGs into D:\\Con Quạ\\Mẫu 21\\mockups\\ AND builds MOCKUP_SHOWCASE.jpg
     (quality 91) in both D:\\Con Quạ\\Mẫu 21\\mockups\\ and this folder.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT_SIZE = 1600
FRONT_BOX = (11, 10, 1010, 634)
BACK_BOX = (11, 654, 1010, 1278)

SRC_DIR = Path(r"D:\Con Quạ\Mẫu 21")
OUT_DIR = SRC_DIR / "mockups"
HERE = Path(__file__).resolve().parent
SCENES_DIR = HERE / "scenes"
EXTS = (".png", ".jpg", ".jpeg", ".webp")

CARD_LABELS = {
    "bg1": "bg1 (Black / Silver — 4 Photos)",
    "bg2": "bg2 (Burgundy / Cream — 1 Photo)",
    "bg3": "bg3 (Brown / Cream — 1 Photo)",
}

SCENE_SPECS = [
    ("01_sage_stars", "scene_01_sage_stars", "01 Sage Stars"),
    ("02_pink_fur", "scene_02_pink_fur", "02 Pink Fur"),
    ("03_sage_wallet", "scene_03_sage_wallet", "03 Sage Wallet"),
    ("04_sage_cozy", "scene_04_sage_cozy", "04 Sage Cozy"),
]


def find_scene(stem: str) -> Optional[Path]:
    for ext in EXTS:
        p = SCENES_DIR / f"{stem}{ext}"
        if p.exists():
            return p
    return None


def crop_cover_square(im: Image.Image, size: int) -> Image.Image:
    w, h = im.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    return im.crop((left, top, left + side, top + side)).resize((size, size), Image.LANCZOS)


def apply_metal_finish(card_rgba: Image.Image, target_w: int) -> Image.Image:
    """Resize card smoothly and add subtle metallic specular sheen + bevel rim highlight."""
    cw, ch = card_rgba.size
    target_h = int(round(ch * (target_w / cw)))
    card = card_rgba.resize((target_w, target_h), Image.LANCZOS).convert("RGBA")
    arr = np.asarray(card, dtype=np.float32)
    alpha = arr[..., 3] / 255.0

    # Gentle diagonal metallic specular sheen (max ~7% white lift so faces/text stay crisp)
    yy, xx = np.mgrid[0:target_h, 0:target_w].astype(np.float32)
    u = xx / max(1.0, target_w - 1.0)
    v = yy / max(1.0, target_h - 1.0)
    band = np.exp(-(((u * 0.85 + v * 0.55) - 0.38) / 0.24) ** 2)
    band2 = 0.35 * np.exp(-(((u * 0.85 + v * 0.55) - 0.82) / 0.16) ** 2)
    sheen = (band + band2) * 16.0  # subtle ~6.3% peak
    arr[..., :3] = np.clip(arr[..., :3] + sheen[..., None] * alpha[..., None], 0, 255)

    # Subtle 1.5px metallic rim highlight (top-left bright, bottom-right dark bevel)
    alpha_img = card.split()[3]
    inner_a = np.asarray(alpha_img.filter(ImageFilter.MinFilter(3)), dtype=np.float32) / 255.0
    rim = np.clip(alpha - inner_a, 0.0, 1.0)
    tl_weight = np.clip(1.0 - (u * 0.75 + v * 0.75), 0.0, 1.0)
    br_weight = np.clip((u * 0.75 + v * 0.75) - 0.5, 0.0, 1.0)
    arr[..., :3] = np.clip(
        arr[..., :3] + rim[..., None] * (tl_weight[..., None] * 48.0 - br_weight[..., None] * 38.0),
        0,
        255,
    )

    return Image.fromarray(arr.astype(np.uint8), mode="RGBA")


def paste_card_with_shadow(
    canvas: Image.Image,
    card_rgba: Image.Image,
    center_xy: Tuple[int, int],
    angle_deg: float,
    shadow_dx: int = 12,
    shadow_dy: int = 16,
    shadow_strength: float = 1.0,
    warm_glow: bool = False,
) -> Tuple[int, int, Image.Image, Tuple[int, int]]:
    """Rotate card cleanly and composite 3-layer soft plush drop shadow onto canvas."""
    rotated = card_rgba.rotate(angle_deg, resample=Image.BICUBIC, expand=True)
    rw, rh = rotated.size
    cx, cy = center_xy
    px = cx - rw // 2
    py = cy - rh // 2

    alpha = rotated.split()[3]

    # 3-layer shadow (ambient wide -> directional mid -> tight contact)
    layers = [
        (48, int(round(42 * shadow_strength)), int(shadow_dx * 0.6), int(shadow_dy * 1.15), (18, 22, 20)),
        (22, int(round(78 * shadow_strength)), shadow_dx, shadow_dy, (16, 18, 17)),
        (6, int(round(115 * shadow_strength)), max(2, shadow_dx // 3), max(3, shadow_dy // 3), (12, 12, 12)),
    ]
    for blur_r, peak_a, dx, dy, tint in layers:
        pad = blur_r * 2 + 4
        sh = Image.new("RGBA", (rw + pad * 2, rh + pad * 2), (0, 0, 0, 0))
        mask_arr = (np.asarray(alpha, dtype=np.float32) * (peak_a / 255.0)).astype(np.uint8)
        solid = Image.new("RGBA", (rw, rh), (*tint, 255))
        solid.putalpha(Image.fromarray(mask_arr, mode="L"))
        sh.paste(solid, (pad, pad), solid)
        sh = sh.filter(ImageFilter.GaussianBlur(blur_r))
        canvas.alpha_composite(sh, (px + dx - pad, py + dy - pad))

    if warm_glow:
        # Very subtle warm fairy-light spill behind card edges
        pad = 36
        glow = Image.new("RGBA", (rw + pad * 2, rh + pad * 2), (0, 0, 0, 0))
        g_mask = (np.asarray(alpha, dtype=np.float32) * 0.14).astype(np.uint8)
        g_col = Image.new("RGBA", (rw, rh), (255, 210, 125, 255))
        g_col.putalpha(Image.fromarray(g_mask, mode="L"))
        glow.paste(g_col, (pad, pad), g_col)
        glow = glow.filter(ImageFilter.GaussianBlur(18))
        canvas.alpha_composite(glow, (px - pad, py - pad))

    canvas.alpha_composite(rotated, (px, py))
    return (px, py, rotated, (rw, rh))


def apply_fur_strand_rim(
    canvas: Image.Image,
    backdrop_rgb: Image.Image,
    card_pos: Tuple[int, int],
    rotated_card: Image.Image,
    rim_height_px: int = 20,
    seed: int = 19,
) -> None:
    """Subtle organic pink faux-fur strand overlap ONLY along the very bottom outer edge."""
    px, py = card_pos
    rw, rh = rotated_card.size
    a = np.asarray(rotated_card.split()[3], dtype=np.float32) / 255.0

    # Find lowest opaque y for each column x
    rng = np.random.default_rng(seed)
    wave = (
        np.sin(np.linspace(0, 9.0 * math.pi, rw)) * 4.5
        + np.sin(np.linspace(0.7, 23.0 * math.pi, rw)) * 3.0
        + rng.normal(0.0, 2.2, size=rw)
    )
    fur_h = np.clip(rim_height_px + wave, 6.0, float(rim_height_px + 12))

    # Build feather mask only inside the very bottom rim of the rotated card
    bottom_y = np.full(rw, -1, dtype=np.int32)
    ys = np.arange(rh)[:, None]
    opaque = a > 0.3
    col_has = opaque.any(axis=0)
    rev_idx = rh - 1 - np.argmax(opaque[::-1, :], axis=0)
    bottom_y[col_has] = rev_idx[col_has]

    mask = np.zeros((rh, rw), dtype=np.float32)
    for x in range(rw):
        by = bottom_y[x]
        if by < 0:
            continue
        depth = int(round(fur_h[x]))
        y0 = max(0, by - depth)
        # Taper smoothly to 0 so strands feather softly onto the rim
        span = np.linspace(0.0, 1.0, by - y0 + 1, dtype=np.float32) ** 1.7
        mask[y0 : by + 1, x] = span * 0.72 * a[y0 : by + 1, x]

    mask_img = Image.fromarray(np.clip(mask * 255.0, 0, 255).astype(np.uint8), mode="L")
    mask_img = mask_img.filter(ImageFilter.GaussianBlur(1.4))

    # Crop matching fur patch from original backdrop
    x0 = max(0, px)
    y0 = max(0, py)
    x1 = min(OUT_SIZE, px + rw)
    y1 = min(OUT_SIZE, py + rh)
    if x1 <= x0 or y1 <= y0:
        return

    fur_patch = backdrop_rgb.crop((x0, y0, x1, y1)).convert("RGBA")
    m_crop = mask_img.crop((x0 - px, y0 - py, x1 - px, y1 - py))
    fur_patch.putalpha(m_crop)
    canvas.alpha_composite(fur_patch, (x0, y0))


def render_scene_01_sage_stars(backdrop: Image.Image, front: Image.Image, back: Image.Image) -> Image.Image:
    canvas = backdrop.convert("RGBA")
    f_card = apply_metal_finish(front, target_w=920)
    b_card = apply_metal_finish(back, target_w=920)
    # Staggered horizontal pairing — zero text/face overlap, centered comfortably inside fairy-light ring
    paste_card_with_shadow(canvas, b_card, center_xy=(980, 1110), angle_deg=6.0, shadow_dx=12, shadow_dy=16, shadow_strength=1.0)
    paste_card_with_shadow(canvas, f_card, center_xy=(625, 505), angle_deg=-7.0, shadow_dx=14, shadow_dy=18, shadow_strength=1.05)
    return canvas


def render_scene_02_pink_fur(backdrop: Image.Image, front: Image.Image, back: Image.Image) -> Image.Image:
    canvas = backdrop.convert("RGBA")
    f_card = apply_metal_finish(front, target_w=920)
    b_card = apply_metal_finish(back, target_w=920)
    bx, by, brot, _ = paste_card_with_shadow(
        canvas, b_card, center_xy=(965, 1085), angle_deg=6.5, shadow_dx=12, shadow_dy=17, shadow_strength=0.92
    )
    # Gentle organic pink fur-strand overlap strictly along bottom edge (< 22 px, far below "since 06.21.2019")
    apply_fur_strand_rim(canvas, backdrop, (bx, by), brot, rim_height_px=18, seed=29)
    paste_card_with_shadow(
        canvas, f_card, center_xy=(630, 505), angle_deg=-6.5, shadow_dx=14, shadow_dy=18, shadow_strength=0.98
    )
    return canvas


def render_scene_03_sage_wallet(backdrop: Image.Image, front: Image.Image, back: Image.Image) -> Image.Image:
    """Pre-wired hook — fine-tune pocket edge coordinates after inspecting scene_03_sage_wallet."""
    canvas = backdrop.convert("RGBA")
    f_card = apply_metal_finish(front, target_w=850)
    b_card = apply_metal_finish(back, target_w=850)
    paste_card_with_shadow(canvas, b_card, center_xy=(520, 1110), angle_deg=-4.5, shadow_dx=11, shadow_dy=15, shadow_strength=1.0)
    paste_card_with_shadow(canvas, f_card, center_xy=(760, 535), angle_deg=2.5, shadow_dx=12, shadow_dy=16, shadow_strength=1.0)
    return canvas


def render_scene_04_sage_cozy(backdrop: Image.Image, front: Image.Image, back: Image.Image) -> Image.Image:
    """Pre-wired hook for closer-up dreamy sage fleece + fairy lights."""
    canvas = backdrop.convert("RGBA")
    f_card = apply_metal_finish(front, target_w=960)
    b_card = apply_metal_finish(back, target_w=960)
    paste_card_with_shadow(
        canvas, b_card, center_xy=(990, 1105), angle_deg=7.5, shadow_dx=13, shadow_dy=18, shadow_strength=1.05, warm_glow=True
    )
    paste_card_with_shadow(
        canvas, f_card, center_xy=(615, 500), angle_deg=-8.0, shadow_dx=15, shadow_dy=20, shadow_strength=1.1, warm_glow=True
    )
    return canvas


RENDERERS = {
    "01_sage_stars": render_scene_01_sage_stars,
    "02_pink_fur": render_scene_02_pink_fur,
    "03_sage_wallet": render_scene_03_sage_wallet,
    "04_sage_cozy": render_scene_04_sage_cozy,
}


def build_showcase(grid_items: List[Tuple[str, List[Tuple[str, Path]]]], out_paths: List[Path]) -> None:
    if not grid_items or not grid_items[0][1]:
        return
    cols = len(grid_items[0][1])
    rows = len(grid_items)
    cell = 520
    pad, gx, gy, hdr_h, lbl_h = 28, 18, 22, 74, 30
    W = pad * 2 + cols * cell + (cols - 1) * gx
    H = pad + hdr_h + rows * (lbl_h + cell) + (rows - 1) * gy + pad

    sheet = Image.new("RGB", (W, H), (242, 239, 234))
    dr = ImageDraw.Draw(sheet)
    try:
        f_title = ImageFont.truetype("georgiab.ttf", 28)
        f_sub = ImageFont.truetype("consola.ttf", 15)
        f_lbl = ImageFont.truetype("consolab.ttf", 14)
    except Exception:
        f_title = f_sub = f_lbl = ImageFont.load_default()

    total_pngs = rows * cols
    dr.text((pad, 18), f"Mau 21 Mockup Showcase ({total_pngs} PNGs — 1600x1600)", fill=(34, 28, 24), font=f_title)
    dr.text((pad, 52), "Source: D:\\Con Qua\\Mau 21\\bg1..bg3.png  |  Zero PSD required", fill=(95, 90, 84), font=f_sub)

    for r_idx, (bg_label, items) in enumerate(grid_items):
        y0 = pad + hdr_h + r_idx * (lbl_h + cell + gy)
        for c_idx, (scene_title, img_path) in enumerate(items):
            x0 = pad + c_idx * (cell + gx)
            dr.text((x0, y0 + 5), f"{bg_label} · {scene_title}", fill=(40, 35, 32), font=f_lbl)
            thumb = Image.open(img_path).convert("RGB").resize((cell, cell), Image.LANCZOS)
            sheet.paste(thumb, (x0, y0 + lbl_h))

    for out_p in out_paths:
        sheet.save(out_p, "JPEG", quality=91, optimize=True)
        print(f"[SHOWCASE] Saved {out_p} ({out_p.stat().st_size / 1024:.1f} KB)")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    active_scenes = []
    for key, stem, title in SCENE_SPECS:
        path = find_scene(stem)
        if path is not None:
            active_scenes.append((key, title, path))
        else:
            print(f"[SKIP] Missing backdrop plate: scenes/{stem}.*")

    if not active_scenes:
        raise RuntimeError(f"No backdrop plates found in {SCENES_DIR}")

    loaded_scenes: Dict[str, Image.Image] = {}
    for key, _title, p in active_scenes:
        loaded_scenes[key] = crop_cover_square(Image.open(p).convert("RGB"), OUT_SIZE)

    grid_items: List[Tuple[str, List[Tuple[str, Path]]]] = []
    for bg_id in ("bg1", "bg2", "bg3"):
        src_path = SRC_DIR / f"{bg_id}.png"
        if not src_path.exists():
            raise FileNotFoundError(f"Missing source card PNG: {src_path}")
        full = Image.open(src_path).convert("RGBA")
        front = full.crop(FRONT_BOX)
        back = full.crop(BACK_BOX)

        row_entries: List[Tuple[str, Path]] = []
        for key, title, _p in active_scenes:
            out_img = RENDERERS[key](loaded_scenes[key], front, back)
            out_file = OUT_DIR / f"{bg_id}_mockup_{key}.png"
            out_img.convert("RGB").save(out_file, "PNG", optimize=True)
            print(f"[OK] {out_file} ({out_file.stat().st_size / (1024 * 1024):.2f} MB)")
            row_entries.append((title, out_file))
        grid_items.append((bg_id, row_entries))

    build_showcase(grid_items, [OUT_DIR / "MOCKUP_SHOWCASE.jpg", HERE / "MOCKUP_SHOWCASE.jpg"])
    print(f"[DONE] Rendered {len(grid_items) * len(active_scenes)} mockup PNG(s) into {OUT_DIR}")


if __name__ == "__main__":
    main()
