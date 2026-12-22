"""Prepare helper PNG assets for Printway 3.35x2.1in 2-sided Metal Wallet Card PSD.

Extracts exact die-cut & safe-zone guide lines from the official Printway TIFF
template (read-only), generates crisp hollow outline heart icon, subtle brushed
Black/Silver/Gold preview card shapes, and clean sample portrait crops from the
project's generated concept sheets.
"""

import os
import numpy as np
from PIL import Image, ImageDraw

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJ_DIR = os.path.dirname(BASE_DIR)
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
PREVIEWS_DIR = os.path.join(BASE_DIR, "previews")
TIF_TEMPLATE = r"D:\Dương Minh Hiếu\Template_3.35x2.1in_Wallet Insert Card_2 sides.tif"


def extract_guides_overlay(tif_path: str, out_path: str) -> None:
    """Extract ONLY the violet die-cut, cyan safe-zone, and center divider line."""
    im = Image.open(tif_path).convert("RGB")
    arr = np.array(im, dtype=np.int16)
    h, w, _ = arr.shape
    assert (w, h) == (1022, 1288), f"Unexpected template size: {w}x{h}"

    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # Violet die-cut border (R~70-120, G~30-80, B~90-140)
    is_violet = (b - g > 20) & (r - g > 12) & (b < 180) & (r < 160) & (g < 120)
    # Cyan safe-zone dashed border (B high, G high, R low)
    is_cyan = (b - r > 60) & (g - r > 40) & (b > 140)
    # Center horizontal split line at y=643..644
    is_divider = np.zeros((h, w), dtype=bool)
    is_divider[643:645, :] = True

    mask = is_violet | is_cyan | is_divider
    # Suppress orange/red text/logo areas inside template instruction zone
    is_orange_text = (r - b > 60) & (r > 160)
    mask &= ~is_orange_text

    # Keep only outer frame bands (remove interior "front"/"back" label artifacts)
    interior_front = np.zeros((h, w), dtype=bool)
    interior_front[60:580, 65:955] = True
    interior_back = np.zeros((h, w), dtype=bool)
    interior_back[705:1225, 65:955] = True
    mask &= ~(interior_front | interior_back)

    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[is_violet & mask, 0] = 148
    rgba[is_violet & mask, 1] = 68
    rgba[is_violet & mask, 2] = 212
    rgba[is_violet & mask, 3] = 230

    rgba[is_cyan & mask, 0] = 0
    rgba[is_cyan & mask, 1] = 190
    rgba[is_cyan & mask, 2] = 235
    rgba[is_cyan & mask, 3] = 220

    rgba[is_divider, 0] = 255
    rgba[is_divider, 1] = 80
    rgba[is_divider, 2] = 80
    rgba[is_divider, 3] = 200

    Image.fromarray(rgba, mode="RGBA").save(out_path, "PNG")
    print(f"Saved guide overlay: {out_path} (nonzero px={int((rgba[:,:,3]>0).sum())})")


def make_heart_icon(out_path: str, size: int = 128) -> None:
    """Draw a crisp anti-aliased hollow white outline heart icon on RGBA."""
    ss = 4  # supersample for silky anti-aliasing
    s = size * ss
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)

    pts = []
    for deg in range(0, 360, 2):
        t = np.deg2rad(deg)
        x = 16.0 * (np.sin(t) ** 3)
        y = 13.0 * np.cos(t) - 5.0 * np.cos(2 * t) - 2.0 * np.cos(3 * t) - np.cos(4 * t)
        px = s * 0.5 + x * (s * 0.0255)
        py = s * 0.46 - y * (s * 0.0255)
        pts.append((px, py))

    stroke = max(6, int(round(s * 0.055)))
    draw.line(pts + [pts[0]], fill=(255, 255, 255, 255), width=stroke, joint="curve")
    out = im.resize((size, size), Image.LANCZOS)
    out.save(out_path, "PNG")
    print(f"Saved heart icon: {out_path}")


def make_brushed_metal_preview(out_path: str, base_rgb, highlight_rgb, seed: int = 7) -> None:
    """Create 1022x1288 RGBA with two brushed metal rounded cards matching die-cut."""
    w, h = 1022, 1288
    rng = np.random.default_rng(seed)
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Build horizontal brushed texture
    def card_texture(cw: int, ch: int) -> Image.Image:
        yy, xx = np.mgrid[0:ch, 0:cw].astype(np.float32)
        diag = (xx / cw * 0.72 + yy / ch * 0.28)
        sheen = np.exp(-((diag - 0.36) ** 2) / 0.11) * 0.65 + np.exp(-((diag - 0.80) ** 2) / 0.16) * 0.28
        # Fine horizontal brushed streaks
        streaks = rng.normal(0.0, 1.0, (ch, 1)) * 0.45 + rng.normal(0.0, 0.22, (ch, cw))
        streaks = np.clip(streaks, -2.0, 2.0)

        rgb = np.zeros((ch, cw, 3), dtype=np.float32)
        for c in range(3):
            col = base_rgb[c] + (highlight_rgb[c] - base_rgb[c]) * sheen + streaks * 4.5
            rgb[:, :, c] = np.clip(col, 0, 255)
        return Image.fromarray(rgb.astype(np.uint8), mode="RGB")

    # Exact die-cut boxes from Printway TIFF
    for (x0, y0, x1, y1) in ((8, 7, 1013, 637), (8, 651, 1013, 1281)):
        cw, ch = x1 - x0, y1 - y0
        tex = card_texture(cw, ch)
        # Anti-aliased rounded mask
        ss = 4
        m = Image.new("L", (cw * ss, ch * ss), 0)
        md = ImageDraw.Draw(m)
        md.rounded_rectangle((0, 0, cw * ss - 1, ch * ss - 1), radius=16 * ss, fill=255)
        m = m.resize((cw, ch), Image.LANCZOS)
        # Subtle metallic rim stroke
        card_rgba = tex.convert("RGBA")
        card_rgba.putalpha(m)
        canvas.paste(card_rgba, (x0, y0), card_rgba)

    canvas.save(out_path, "PNG")
    print(f"Saved metal preview: {out_path}")


def extract_sample_photos() -> None:
    """Extract clean sample family portraits from concept_01.png & concept_06_6photos.png."""
    c1_path = os.path.join(PROJ_DIR, "02_concepts", "concept_01.png")
    c6_path = os.path.join(PROJ_DIR, "02_concepts", "concept_06_6photos.png")

    def detect_front_card(im: Image.Image):
        arr = np.array(im, dtype=np.float32)
        h, w, _ = arr.shape
        bg = np.median(
            np.concatenate([arr[15:40, 15:60].reshape(-1, 3), arr[15:40, w - 60 : w - 15].reshape(-1, 3)], axis=0),
            axis=0,
        )
        y0_lim, y1_lim = int(h * 0.06), int(h * 0.50)
        roi = arr[y0_lim:y1_lim]
        diff = np.linalg.norm(roi - bg, axis=2)
        gx = np.abs(np.diff(roi, axis=1, prepend=roi[:, :1])).max(axis=2)
        gy = np.abs(np.diff(roi, axis=0, prepend=roi[:1, :])).max(axis=2)
        strong = (diff > 30.0) | (gx > 20.0) | (gy > 20.0)
        ys = np.where(strong.sum(axis=1) > (w * 0.12))[0]
        xs = np.where(strong.sum(axis=0) > int(h * 0.08))[0]
        return int(xs.min()), y0_lim + int(ys.min()), int(xs.max()), y0_lim + int(ys.max())

    def find_photo_bottom(card_arr: np.ndarray) -> int:
        # White strip begins when row mean luminance jumps > 235
        lum = card_arr.mean(axis=(1, 2))
        for y in range(int(card_arr.shape[0] * 0.55), card_arr.shape[0]):
            if lum[y] > 232:
                return y - 2
        return int(card_arr.shape[0] * 0.72)

    # Sample 1: Full-bleed kids photo from concept_01.png (trim corners & shadow cleanly)
    c1 = Image.open(c1_path).convert("RGB")
    x0, y0, x1, y1 = detect_front_card(c1)
    c1_card = c1.crop((x0, y0, x1, y1))
    pb1 = find_photo_bottom(np.array(c1_card))
    s1 = c1_card.crop((14, 14, c1_card.width - 26, pb1 - 2))
    s1.save(os.path.join(ASSETS_DIR, "sample_hero_1photo.png"), "PNG")
    print(f"Saved sample_hero_1photo.png: {s1.size}")

    # Samples 1..6 from 2x3 grid in concept_06_6photos.png (trim outer rounded corners & white gutters)
    c6 = Image.open(c6_path).convert("RGB")
    x0, y0, x1, y1 = detect_front_card(c6)
    c6_card = c6.crop((x0, y0, x1, y1))
    pb6 = find_photo_bottom(np.array(c6_card))
    grid = c6_card.crop((12, 12, c6_card.width - 22, pb6 - 2))
    gw, gh = grid.size
    cw = gw / 3.0
    ch = gh / 2.0
    pad = 8
    idx = 1
    for r in range(2):
        for c in range(3):
            bx0 = int(round(c * cw)) + pad
            by0 = int(round(r * ch)) + pad
            bx1 = int(round((c + 1) * cw)) - pad
            by1 = int(round((r + 1) * ch)) - pad
            cell = grid.crop((bx0, by0, bx1, by1))
            out_p = os.path.join(ASSETS_DIR, f"sample_photo_{idx}.png")
            cell.save(out_p, "PNG")
            print(f"Saved sample_photo_{idx}.png: {cell.size}")
            idx += 1


def main() -> None:
    os.makedirs(ASSETS_DIR, exist_ok=True)
    os.makedirs(PREVIEWS_DIR, exist_ok=True)

    extract_guides_overlay(TIF_TEMPLATE, os.path.join(ASSETS_DIR, "printway_guides_overlay.png"))
    make_heart_icon(os.path.join(ASSETS_DIR, "heart_outline_white.png"), size=128)
    make_brushed_metal_preview(
        os.path.join(ASSETS_DIR, "preview_black_metal.png"),
        base_rgb=(20, 20, 22),
        highlight_rgb=(54, 56, 62),
        seed=11,
    )
    make_brushed_metal_preview(
        os.path.join(ASSETS_DIR, "preview_silver_metal.png"),
        base_rgb=(192, 196, 202),
        highlight_rgb=(236, 239, 244),
        seed=22,
    )
    make_brushed_metal_preview(
        os.path.join(ASSETS_DIR, "preview_gold_metal.png"),
        base_rgb=(202, 168, 96),
        highlight_rgb=(242, 219, 158),
        seed=33,
    )
    extract_sample_photos()
    print("DONE: All wallet card assets prepared.")


if __name__ == "__main__":
    main()
