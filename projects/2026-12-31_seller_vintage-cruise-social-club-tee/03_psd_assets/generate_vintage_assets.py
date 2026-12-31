import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

BASE_DIR = Path(__file__).resolve().parent
RAW_PATH = BASE_DIR / "raw" / "01_cruise_art_notext_raw.png"
ASSETS_DIR = BASE_DIR / "assets"
CHECK_PATH = BASE_DIR / "_scratch_assets_check.jpg"
METRICS_PATH = BASE_DIR / "layout_metrics.json"

CANVAS_W = 4500
CANVAS_H = 5100
TARGET_ART_W = 3420
TARGET_ART_MAX_H = 2900
ART_TOP_Y = 820  # Leaves y=0..820 (and wider sides) for arched "SAIL AWAY"

ICONS_W = 3740
ICONS_H = 280

COLORWAYS = [
    {"id": 1, "slug": "Ivory", "garment": "Ivory", "ink_name": "Dusty Blue", "hex": "#5B82B3", "bg_hex": "#F3EFE6"},
    {"id": 2, "slug": "Pepper", "garment": "Pepper", "ink_name": "Sand", "hex": "#E8CDA4", "bg_hex": "#3B3A3B"},
    {"id": 3, "slug": "Moss", "garment": "Moss", "ink_name": "Cream", "hex": "#F4E8CC", "bg_hex": "#4E5847"},
    {"id": 4, "slug": "Chambray", "garment": "Chambray", "ink_name": "Navy", "hex": "#2B4668", "bg_hex": "#B8C7D6"},
    {"id": 5, "slug": "Blossom", "garment": "Blossom", "ink_name": "Brick Red", "hex": "#A8464C", "bg_hex": "#E8C6C8"},
    {"id": 6, "slug": "BlueSpruce", "garment": "Blue Spruce", "ink_name": "Butter Yellow", "hex": "#F2D58C", "bg_hex": "#3B5756"},
    {"id": 7, "slug": "Mustard", "garment": "Mustard", "ink_name": "Brown", "hex": "#5A3820", "bg_hex": "#CFA24C"},
    {"id": 8, "slug": "Berry", "garment": "Berry", "ink_name": "Blush Pink", "hex": "#F6CFD3", "bg_hex": "#6E3446"},
    {"id": 9, "slug": "White", "garment": "White", "ink_name": "Moss Green", "hex": "#4F6B4C", "bg_hex": "#F8F8F6"},
]


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def tint_alpha(alpha_u8: np.ndarray, rgb: tuple[int, int, int]) -> Image.Image:
    h, w = alpha_u8.shape
    out = np.empty((h, w, 4), dtype=np.uint8)
    out[:, :, 0] = rgb[0]
    out[:, :, 1] = rgb[1]
    out[:, :, 2] = rgb[2]
    out[:, :, 3] = alpha_u8
    return Image.fromarray(out, mode="RGBA")


def extract_monochrome_alpha(img: Image.Image) -> np.ndarray:
    arr = np.asarray(img.convert("RGB"), dtype=np.float32)
    # Trim thin border artifacts if any
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    # Use distance from pure white weighted toward Red/Green because dusty blue (#5B82B3) is lowest in Red
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    min_c = np.minimum(np.minimum(r, g), b)
    score = 0.55 * lum + 0.45 * min_c

    # Auto-detect ink dark floor (robust percentile of strongly inked pixels)
    dark_pixels = score[score < 210.0]
    if dark_pixels.size > 500:
        ink_lo = float(np.percentile(dark_pixels, 18))
    else:
        ink_lo = 115.0
    bg_hi = 242.0
    # Clamp ink_lo to a sensible band so linework stays solid and subtle vintage texture remains
    ink_lo = max(40.0, min(165.0, ink_lo + 14.0))

    alpha = (bg_hi - score) / max(1.0, (bg_hi - ink_lo))
    alpha = np.clip(alpha, 0.0, 1.0)
    # Gentle contrast curve to eliminate faint JPEG haze while keeping crisp edges & vintage specks
    alpha = np.where(alpha < 0.08, 0.0, alpha)
    alpha = np.power(alpha, 0.88)
    return np.clip(np.round(alpha * 255.0), 0, 255).astype(np.uint8)


def find_trim_bbox(alpha: np.ndarray, thresh: int = 16, pad: int = 10) -> tuple[int, int, int, int]:
    h, w = alpha.shape
    ys, xs = np.where(alpha > thresh)
    if xs.size == 0:
        raise ValueError("Extracted alpha is empty! Check input artwork.")
    x0 = max(0, int(xs.min()) - pad)
    y0 = max(0, int(ys.min()) - pad)
    x1 = min(w, int(xs.max()) + 1 + pad)
    y1 = min(h, int(ys.max()) + 1 + pad)
    return (x0, y0, x1, y1)


def estimate_horizon_y(alpha_resized: np.ndarray) -> int:
    # Look in bottom 28% of the artwork for the widest horizontal density row (shoreline/horizon)
    h, w = alpha_resized.shape
    y_start = int(h * 0.72)
    row_cov = (alpha_resized[y_start:, :] > 40).mean(axis=1)
    # Smooth slightly with moving average
    k = 7
    if row_cov.size >= k:
        smoothed = np.convolve(row_cov, np.ones(k) / k, mode="same")
    else:
        smoothed = row_cov
    best_rel = int(np.argmax(smoothed))
    return y_start + best_rel


def build_flank_icons_alpha() -> np.ndarray:
    """4x supersampled crisp outlined 5-point star (left) + tilted nautical anchor (right)."""
    ss = 4
    w, h = ICONS_W * ss, ICONS_H * ss
    img = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(img)

    # 1. Left vintage outlined 5-point star (centered at x=455, y=140)
    cx, cy = 455 * ss, 140 * ss
    r_out = 72 * ss
    r_in = 30 * ss
    pts = []
    for i in range(10):
        ang = math.radians(-90 + i * 36)
        rad = r_out if i % 2 == 0 else r_in
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    draw.polygon(pts, outline=255, width=12 * ss)
    draw.ellipse((cx - 10 * ss, cy - 10 * ss, cx + 10 * ss, cy + 10 * ss), fill=255)

    # 2. Right classic vintage nautical anchor tilted -30 deg (drawn upright on temp tile then rotated)
    tw = 300 * ss
    tile = Image.new("L", (tw, tw), 0)
    td = ImageDraw.Draw(tile)
    acx = tw // 2
    stroke = 20 * ss

    # Shackle ring at top
    ring_r = 20 * ss
    ring_cy = 52 * ss
    td.ellipse(
        (acx - ring_r, ring_cy - ring_r, acx + ring_r, ring_cy + ring_r),
        outline=255,
        width=11 * ss,
    )
    # Vertical shank
    shank_top = 72 * ss
    shank_bot = 232 * ss
    td.line((acx, shank_top, acx, shank_bot), fill=255, width=stroke)
    td.ellipse((acx - 11 * ss, shank_bot - 11 * ss, acx + 11 * ss, shank_bot + 11 * ss), fill=255)

    # Horizontal stock bar with knobbed ends
    stock_y = 104 * ss
    stock_hw = 54 * ss
    td.line((acx - stock_hw, stock_y, acx + stock_hw, stock_y), fill=255, width=16 * ss)
    for sx in (acx - stock_hw, acx + stock_hw):
        td.ellipse((sx - 11 * ss, stock_y - 11 * ss, sx + 11 * ss, stock_y + 11 * ss), fill=255)

    # Curved fluke arc
    arc_bbox = (acx - 78 * ss, 110 * ss, acx + 78 * ss, 238 * ss)
    td.arc(arc_bbox, start=18, end=162, fill=255, width=stroke)

    # Fluke arrow tips (left and right)
    l_base_x, l_base_y = acx - 68 * ss, 194 * ss
    td.polygon(
        [
            (l_base_x - 20 * ss, l_base_y - 22 * ss),
            (l_base_x - 17 * ss, l_base_y + 22 * ss),
            (l_base_x + 17 * ss, l_base_y + 3 * ss),
        ],
        fill=255,
    )
    r_base_x, r_base_y = acx + 68 * ss, 194 * ss
    td.polygon(
        [
            (r_base_x + 20 * ss, r_base_y - 22 * ss),
            (r_base_x + 17 * ss, r_base_y + 22 * ss),
            (r_base_x - 17 * ss, r_base_y + 3 * ss),
        ],
        fill=255,
    )

    tile_rot = tile.rotate(-30, resample=Image.Resampling.BICUBIC, expand=True)
    # Paste centered at x=3295, y=140
    rx, ry = tile_rot.size
    paste_x = 3295 * ss - rx // 2
    paste_y = 140 * ss - ry // 2
    img.paste(tile_rot, (paste_x, paste_y), tile_rot)

    out = img.resize((ICONS_W, ICONS_H), resample=Image.Resampling.LANCZOS)
    return np.asarray(out, dtype=np.uint8)


def main() -> None:
    if not RAW_PATH.exists():
        raise FileNotFoundError(f"Missing raw asset: {RAW_PATH}")
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    raw_img = Image.open(RAW_PATH)
    alpha_full = extract_monochrome_alpha(raw_img)
    x0, y0, x1, y1 = find_trim_bbox(alpha_full, thresh=18, pad=10)
    alpha_crop = alpha_full[y0:y1, x0:x1]
    cw, ch = alpha_crop.shape[1], alpha_crop.shape[0]
    print(f"[INFO] Raw size: {raw_img.size}, trimmed bbox: ({x0},{y0})-({x1},{y1}) -> {cw}x{ch}")

    scale = min(TARGET_ART_W / cw, TARGET_ART_MAX_H / ch)
    new_w = int(round(cw * scale))
    new_h = int(round(ch * scale))
    art_alpha_img = Image.fromarray(alpha_crop, mode="L").resize((new_w, new_h), Image.Resampling.LANCZOS)
    art_alpha = np.asarray(art_alpha_img, dtype=np.uint8)

    art_x0 = (CANVAS_W - new_w) // 2
    art_y0 = ART_TOP_Y
    horizon_local_y = estimate_horizon_y(art_alpha)
    horizon_canvas_y = art_y0 + horizon_local_y

    icons_alpha = build_flank_icons_alpha()
    icons_x0 = (CANVAS_W - ICONS_W) // 2

    metrics = {
        "canvas_w": CANVAS_W,
        "canvas_h": CANVAS_H,
        "art_x0": art_x0,
        "art_y0": art_y0,
        "art_w": new_w,
        "art_h": new_h,
        "horizon_local_y": horizon_local_y,
        "horizon_canvas_y": horizon_canvas_y,
        "icons_x0": icons_x0,
        "icons_w": ICONS_W,
        "icons_h": ICONS_H,
        "colorways": COLORWAYS,
    }
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(f"[INFO] Fitted art: {new_w}x{new_h} at ({art_x0}, {art_y0}), horizon_canvas_y={horizon_canvas_y}")

    for item in COLORWAYS:
        rgb = hex_to_rgb(item["hex"])
        idx = f"{item['id']:02d}"
        slug = item["slug"]

        art_out = ASSETS_DIR / f"art_{idx}_{slug}.png"
        icons_out = ASSETS_DIR / f"icons_{idx}_{slug}.png"
        tint_alpha(art_alpha, rgb).save(art_out, format="PNG")
        tint_alpha(icons_alpha, rgb).save(icons_out, format="PNG")

    # Save visual check sheet (Ivory + Pepper side-by-side at 1/4 scale with safe-zone guides)
    pw, ph = CANVAS_W // 4, CANVAS_H // 4
    sheet = Image.new("RGB", (pw * 2 + 40, ph + 80), (240, 240, 240))
    draw = ImageDraw.Draw(sheet)

    for col, idx_cfg in enumerate([COLORWAYS[0], COLORWAYS[1]]):
        bg = Image.new("RGBA", (CANVAS_W, CANVAS_H), hex_to_rgb(idx_cfg["bg_hex"]) + (255,))
        art_rgba = Image.open(ASSETS_DIR / f"art_{idx_cfg['id']:02d}_{idx_cfg['slug']}.png")
        icons_rgba = Image.open(ASSETS_DIR / f"icons_{idx_cfg['id']:02d}_{idx_cfg['slug']}.png")
        bg.alpha_composite(art_rgba, (art_x0, art_y0))
        bg.alpha_composite(icons_rgba, (icons_x0, 4240))
        tile = bg.convert("RGB").resize((pw, ph), Image.Resampling.LANCZOS)
        td = ImageDraw.Draw(tile)
        # Guide lines: top art edge, horizon line, bottom art edge
        for gy, col_rgb in [(art_y0 // 4, (220, 60, 60)), (horizon_canvas_y // 4, (40, 180, 80)), ((art_y0 + new_h) // 4, (220, 140, 30))]:
            td.line((0, gy, pw, gy), fill=col_rgb, width=2)
        ox = 16 + col * (pw + 12)
        sheet.paste(tile, (ox, 56))
        draw.text((ox + 16, 18), f"#{idx_cfg['id']} {idx_cfg['garment']} ({idx_cfg['hex']}) | art={new_w}x{new_h} @ ({art_x0},{art_y0})", fill=(30, 30, 30))

    sheet.save(CHECK_PATH, format="JPEG", quality=90)
    print(f"[INFO] Saved check sheet: {CHECK_PATH}")


if __name__ == "__main__":
    main()
