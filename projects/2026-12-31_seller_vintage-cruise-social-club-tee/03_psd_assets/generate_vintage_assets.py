import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE_DIR = Path(__file__).resolve().parent
RAW_PATH = BASE_DIR / "raw" / "01_cruise_art_notext_raw.png"
ASSETS_DIR = BASE_DIR / "assets"
CHECK_PATH = BASE_DIR / "_scratch_assets_check.jpg"
METRICS_PATH = BASE_DIR / "layout_metrics.json"
PATINA_MASK_PATH = ASSETS_DIR / "vintage_text_patina_mask.png"

CANVAS_W = 4500
CANVAS_H = 5100

TARGET_ART_W = 4040
TARGET_ART_MAX_H = 3400
ART_TOP_Y = 700  # Fills canvas generously with ~4% side margins matching reference

WAVES_W = 3900
WAVES_H = 620

ICONS_W = 4100
ICONS_H = 330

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
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    min_c = np.minimum(np.minimum(r, g), b)
    score = 0.55 * lum + 0.45 * min_c

    dark_pixels = score[score < 210.0]
    if dark_pixels.size > 500:
        ink_lo = float(np.percentile(dark_pixels, 18))
    else:
        ink_lo = 115.0
    bg_hi = 242.0
    ink_lo = max(40.0, min(165.0, ink_lo + 14.0))

    alpha = (bg_hi - score) / max(1.0, (bg_hi - ink_lo))
    alpha = np.clip(alpha, 0.0, 1.0)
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
    h, _ = alpha_resized.shape
    y_start = int(h * 0.72)
    row_cov = (alpha_resized[y_start:, :] > 40).mean(axis=1)
    k = 7
    if row_cov.size >= k:
        smoothed = np.convolve(row_cov, np.ones(k) / k, mode="same")
    else:
        smoothed = row_cov
    return y_start + int(np.argmax(smoothed))


def make_patina_speckle(h: int, w: int, seed: int, hole_ratio: float = 0.08) -> np.ndarray:
    """Returns float32 mask in [0..1] (mostly 1.0, fine organic ink-fleck cutouts near 0.0)."""
    rng = np.random.default_rng(seed)
    # Multi-scale organic flecks without big blotches
    n_fine = rng.random((max(1, h // 4), max(1, w // 4)), dtype=np.float32)
    fine_img = Image.fromarray(np.uint8(n_fine * 255), mode="L").filter(ImageFilter.GaussianBlur(0.8))
    fine = np.asarray(fine_img.resize((w, h), Image.Resampling.BILINEAR), dtype=np.float32) / 255.0

    n_med = rng.random((max(1, h // 14), max(1, w // 14)), dtype=np.float32)
    med_img = Image.fromarray(np.uint8(n_med * 255), mode="L").filter(ImageFilter.GaussianBlur(1.2))
    med = np.asarray(med_img.resize((w, h), Image.Resampling.BICUBIC), dtype=np.float32) / 255.0

    # Slight horizontal cotton-slub texture
    n_slub = rng.random((max(1, h // 6), max(1, w // 36)), dtype=np.float32)
    slub = np.asarray(
        Image.fromarray(np.uint8(n_slub * 255), mode="L").resize((w, h), Image.Resampling.BILINEAR),
        dtype=np.float32,
    ) / 255.0

    field = 0.48 * fine + 0.34 * med + 0.18 * slub
    thresh = float(np.percentile(field, hole_ratio * 100.0))
    # Soft crisp screenprint edge ramp
    keep = np.clip((field - (thresh - 0.035)) / 0.07, 0.0, 1.0)
    return keep


def build_ocean_waves_alpha() -> np.ndarray:
    """2x supersampled engraved horizontal tapered ocean wave ripples (airier, zero mud)."""
    ss = 2
    w, h = WAVES_W * ss, WAVES_H * ss
    img = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(img)
    rng = np.random.default_rng(1927)

    num_rows = 11
    y_top = 24 * ss
    y_bot = (WAVES_H - 28) * ss
    row_ys = np.linspace(y_top, y_bot, num_rows)

    for idx, ry in enumerate(row_ys):
        t = idx / max(1, num_rows - 1)
        # Wider near shoreline, gently tapering narrower near bottom
        half_span = (0.48 - 0.12 * (t ** 1.15)) * w
        cx = w / 2.0
        left_lim = cx - half_span
        right_lim = cx + half_span
        x = left_lim + rng.uniform(0, 60 * ss)
        stroke_base = (12.5 - 3.5 * t) * ss

        while x < right_lim - 90 * ss:
            seg_len = rng.uniform(150, 420) * ss
            if x + seg_len > right_lim:
                seg_len = right_lim - x
            # Leave slight gap in middle rows for wave rhythm
            gap = rng.uniform(48, 175) * ss
            if t > 0.35 and rng.random() < 0.25:
                gap += rng.uniform(120, 260) * ss

            # Build gentle undulating tapered ribbon polygon
            steps = 12
            amp = rng.uniform(2.5, 6.5) * ss
            phase = rng.uniform(0, math.pi * 2)
            freq = rng.uniform(1.0, 2.2)
            y_off = rng.uniform(-7, 7) * ss

            top_pts = []
            bot_pts = []
            for s in range(steps + 1):
                u = s / steps
                px = x + u * seg_len
                wave_y = ry + y_off + math.sin(phase + u * math.pi * freq) * amp
                # Smooth taper at both tips (hand-engraved look)
                taper = math.sin(u * math.pi) ** 0.55
                half_th = 0.5 * stroke_base * taper
                top_pts.append((px, wave_y - half_th))
                bot_pts.append((px, wave_y + half_th))

            draw.polygon(top_pts + bot_pts[::-1], fill=255)
            x += seg_len + gap

    out = img.resize((WAVES_W, WAVES_H), resample=Image.Resampling.LANCZOS)
    arr = np.asarray(out, dtype=np.float32)
    # Apply subtle matching vintage patina flecks (~8%)
    patina = make_patina_speckle(WAVES_H, WAVES_W, seed=2028, hole_ratio=0.07)
    arr = arr * (0.28 + 0.72 * patina)
    return np.clip(np.round(arr), 0, 255).astype(np.uint8)


def build_flank_icons_alpha() -> np.ndarray:
    """4x supersampled bolder vintage 5-point star (left) + chunky tilted nautical anchor (right)."""
    ss = 4
    w, h = ICONS_W * ss, ICONS_H * ss
    img = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(img)

    # 1. Left vintage outlined 5-point star (centered at x=380, y=165)
    cx, cy = 380 * ss, 165 * ss
    r_out = 86 * ss
    r_in = 36 * ss
    pts = []
    for i in range(10):
        ang = math.radians(-90 + i * 36)
        rad = r_out if i % 2 == 0 else r_in
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    draw.polygon(pts, outline=255, width=15 * ss)
    draw.ellipse((cx - 13 * ss, cy - 13 * ss, cx + 13 * ss, cy + 13 * ss), fill=255)

    # 2. Right chunky classic vintage nautical anchor tilted -32 deg (~260 px tall)
    tw = 350 * ss
    tile = Image.new("L", (tw, tw), 0)
    td = ImageDraw.Draw(tile)
    acx = tw // 2
    stroke = 29 * ss

    # Shackle ring at top
    ring_r = 26 * ss
    ring_cy = 54 * ss
    td.ellipse(
        (acx - ring_r, ring_cy - ring_r, acx + ring_r, ring_cy + ring_r),
        outline=255,
        width=15 * ss,
    )
    # Thick vertical shank
    shank_top = 80 * ss
    shank_bot = 276 * ss
    td.line((acx, shank_top, acx, shank_bot), fill=255, width=stroke)
    td.ellipse((acx - 15 * ss, shank_bot - 15 * ss, acx + 15 * ss, shank_bot + 15 * ss), fill=255)

    # Thick horizontal stock bar with rounded knobbed ends
    stock_y = 122 * ss
    stock_hw = 68 * ss
    td.line((acx - stock_hw, stock_y, acx + stock_hw, stock_y), fill=255, width=23 * ss)
    for sx in (acx - stock_hw, acx + stock_hw):
        td.ellipse((sx - 15 * ss, stock_y - 15 * ss, sx + 15 * ss, stock_y + 15 * ss), fill=255)

    # Bold curved fluke arc
    arc_bbox = (acx - 98 * ss, 124 * ss, acx + 98 * ss, 282 * ss)
    td.arc(arc_bbox, start=16, end=164, fill=255, width=stroke)

    # Chunky triangular fluke arrow tips
    l_base_x, l_base_y = acx - 86 * ss, 226 * ss
    td.polygon(
        [
            (l_base_x - 26 * ss, l_base_y - 28 * ss),
            (l_base_x - 22 * ss, l_base_y + 30 * ss),
            (l_base_x + 24 * ss, l_base_y + 6 * ss),
        ],
        fill=255,
    )
    r_base_x, r_base_y = acx + 86 * ss, 226 * ss
    td.polygon(
        [
            (r_base_x + 26 * ss, r_base_y - 28 * ss),
            (r_base_x + 22 * ss, r_base_y + 30 * ss),
            (r_base_x - 24 * ss, r_base_y + 6 * ss),
        ],
        fill=255,
    )

    tile_rot = tile.rotate(-32, resample=Image.Resampling.BICUBIC, expand=True)
    rx, ry = tile_rot.size
    paste_x = 3720 * ss - rx // 2
    paste_y = 165 * ss - ry // 2
    img.paste(tile_rot, (paste_x, paste_y), tile_rot)

    out = img.resize((ICONS_W, ICONS_H), resample=Image.Resampling.LANCZOS)
    return np.asarray(out, dtype=np.uint8)


def build_text_patina_mask() -> None:
    """Saves 4500x5100 grayscale L mask with delicate ~4.5% vintage screenprint flecks."""
    mw, mh = CANVAS_W // 2, CANVAS_H // 2
    keep = make_patina_speckle(mh, mw, seed=2027, hole_ratio=0.045)
    # Subtle soft floor (0.36) so ink looks gently faded without harsh white bite-marks
    mask_u8 = np.clip(np.round((0.36 + 0.64 * keep) * 255.0), 0, 255).astype(np.uint8)
    full = Image.fromarray(mask_u8, mode="L").resize((CANVAS_W, CANVAS_H), Image.Resampling.BILINEAR)
    full.save(PATINA_MASK_PATH, format="PNG")
    pct_cut = float((mask_u8 < 200).mean() * 100.0)
    print(f"[INFO] Saved vintage text patina mask: {PATINA_MASK_PATH.name} (distress={pct_cut:.1f}%)")


def main() -> None:
    if not RAW_PATH.exists():
        raise FileNotFoundError(f"Missing raw asset: {RAW_PATH}")
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    raw_img = Image.open(RAW_PATH)
    alpha_full = extract_monochrome_alpha(raw_img)
    x0, y0, x1, y1 = find_trim_bbox(alpha_full, thresh=18, pad=10)
    alpha_crop = alpha_full[y0:y1, x0:x1].copy()
    cw, ch = alpha_crop.shape[1], alpha_crop.shape[0]
    # Remove the 2 isolated hawsepipe/anchor blobs on the lower bow hull (safe padding, zero collateral)
    # Left blob bbox=(264,413)-(293,450), Right blob bbox=(366,414)-(394,452) in 661x547 crop
    alpha_crop[408:457, 259:298] = 0
    alpha_crop[408:457, 361:399] = 0
    print(f"[INFO] Raw size: {raw_img.size}, trimmed bbox: ({x0},{y0})-({x1},{y1}) -> {cw}x{ch} (bow blobs removed)")

    scale = min(TARGET_ART_W / cw, TARGET_ART_MAX_H / ch)
    new_w = int(round(cw * scale))
    new_h = int(round(ch * scale))
    art_alpha_img = Image.fromarray(alpha_crop, mode="L").resize((new_w, new_h), Image.Resampling.LANCZOS)
    art_alpha = np.asarray(art_alpha_img, dtype=np.uint8)

    art_x0 = (CANVAS_W - new_w) // 2
    art_y0 = ART_TOP_Y
    horizon_local_y = estimate_horizon_y(art_alpha)
    horizon_canvas_y = art_y0 + horizon_local_y

    waves_alpha = build_ocean_waves_alpha()
    waves_x0 = (CANVAS_W - WAVES_W) // 2
    waves_y0 = max(3600, horizon_canvas_y - 10)

    icons_alpha = build_flank_icons_alpha()
    icons_x0 = (CANVAS_W - ICONS_W) // 2

    build_text_patina_mask()

    metrics = {
        "canvas_w": CANVAS_W,
        "canvas_h": CANVAS_H,
        "art_x0": art_x0,
        "art_y0": art_y0,
        "art_w": new_w,
        "art_h": new_h,
        "horizon_local_y": horizon_local_y,
        "horizon_canvas_y": horizon_canvas_y,
        "waves_x0": waves_x0,
        "waves_y0": waves_y0,
        "waves_w": WAVES_W,
        "waves_h": WAVES_H,
        "icons_x0": icons_x0,
        "icons_w": ICONS_W,
        "icons_h": ICONS_H,
        "colorways": COLORWAYS,
    }
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(
        f"[INFO] Fitted art: {new_w}x{new_h} at ({art_x0}, {art_y0}), "
        f"horizon_canvas_y={horizon_canvas_y}, waves_y0={waves_y0}"
    )

    for item in COLORWAYS:
        rgb = hex_to_rgb(item["hex"])
        idx = f"{item['id']:02d}"
        slug = item["slug"]

        tint_alpha(art_alpha, rgb).save(ASSETS_DIR / f"art_{idx}_{slug}.png", format="PNG")
        tint_alpha(waves_alpha, rgb).save(ASSETS_DIR / f"waves_{idx}_{slug}.png", format="PNG")
        tint_alpha(icons_alpha, rgb).save(ASSETS_DIR / f"icons_{idx}_{slug}.png", format="PNG")

    # Quick visual check sheet (Ivory + Pepper)
    pw, ph = CANVAS_W // 4, CANVAS_H // 4
    sheet = Image.new("RGB", (pw * 2 + 40, ph + 80), (240, 240, 240))
    draw = ImageDraw.Draw(sheet)

    for col, idx_cfg in enumerate([COLORWAYS[0], COLORWAYS[1]]):
        bg = Image.new("RGBA", (CANVAS_W, CANVAS_H), hex_to_rgb(idx_cfg["bg_hex"]) + (255,))
        waves_rgba = Image.open(ASSETS_DIR / f"waves_{idx_cfg['id']:02d}_{idx_cfg['slug']}.png")
        art_rgba = Image.open(ASSETS_DIR / f"art_{idx_cfg['id']:02d}_{idx_cfg['slug']}.png")
        icons_rgba = Image.open(ASSETS_DIR / f"icons_{idx_cfg['id']:02d}_{idx_cfg['slug']}.png")
        bg.alpha_composite(waves_rgba, (waves_x0, waves_y0))
        bg.alpha_composite(art_rgba, (art_x0, art_y0))
        bg.alpha_composite(icons_rgba, (icons_x0, 4340))
        tile = bg.convert("RGB").resize((pw, ph), Image.Resampling.LANCZOS)
        ox = 16 + col * (pw + 12)
        sheet.paste(tile, (ox, 56))
        draw.text((ox + 16, 18), f"#{idx_cfg['id']} {idx_cfg['garment']} ({idx_cfg['hex']}) | art={new_w}x{new_h}", fill=(30, 30, 30))

    sheet.save(CHECK_PATH, format="JPEG", quality=90)
    print(f"[INFO] Saved check sheet: {CHECK_PATH}")


if __name__ == "__main__":
    main()
