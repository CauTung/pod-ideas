"""Render 2x2 showcase preview + Boyfriend custom-text proof from the 300 DPI modular assets
and normalize build_psd.jsx CRLF UTF-8 (no BOM).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
ASSETS = BASE / "assets"
PREVIEWS = BASE / "previews"
PREVIEWS.mkdir(exist_ok=True)

sys.path.insert(0, str(BASE))
import prepare_assets as pa


def normalize_jsx_crlf() -> None:
    jsx = BASE / "build_psd.jsx"
    txt = jsx.read_bytes().decode("utf-8-sig")
    txt = re.sub(r"(?<!\r)\n", "\r\n", txt)
    jsx.write_bytes(txt.encode("utf-8"))
    print("JSX CRLF normalized:", jsx.name)


def render_preview_word(word: str, cw: dict) -> Image.Image:
    font_size = 395
    font = pa.load_font(font_size)
    advs = [max(1, int(font.getlength(ch) * 0.93)) for ch in word]
    total_w = sum(advs)
    max_w = int(pa.WORK_SIZE * 0.88)
    if total_w > max_w:
        scale = max_w / total_w
        font_size = int(font_size * scale)
        font = pa.load_font(font_size)
        advs = [max(1, int(font.getlength(ch) * 0.93)) for ch in word]
        total_w = sum(advs)

    x_cur = (pa.WORK_SIZE - total_w) // 2
    y_top = int(pa.WORK_SIZE * 0.655)
    modes = [
        "silver", "glossy_black", "metallic", "silver", "silver",
        "glossy_black", "metallic", "glossy_black", "metallic", "silver",
    ]
    fill_layer = Image.new("RGBA", (pa.WORK_SIZE, pa.WORK_SIZE), (0, 0, 0, 0))
    for i, ch in enumerate(word):
        md = modes[i % len(modes)]
        g = pa.render_chrome_glyph(
            ch, font_size, (x_cur, y_top),
            cw["deep"], cw["primary"], cw["bright"],
            mode=md, extra_shear=0.02,
        )
        fill_layer = Image.alpha_composite(fill_layer, g)
        x_cur += advs[i]

    arr = np.array(fill_layer)
    ys, xs = np.where(arr[..., 3] > 20)
    if len(ys):
        cy = (ys.min() + ys.max()) / 2.0
        dy = int(pa.WORK_SIZE * 0.765 - cy)
        shifted = Image.new("RGBA", (pa.WORK_SIZE, pa.WORK_SIZE), (0, 0, 0, 0))
        shifted.paste(fill_layer, (0, dy))
        fill_layer = shifted

    return pa.apply_sticker_contours(
        fill_layer, white_px=13.0, black_px=22.0, color_px=22.0, stroke_rgb=cw["stroke"],
    )


def compose_colorway(cw: dict, word: str = "Girlfriend") -> Image.Image:
    bg = Image.new("RGBA", (pa.WORK_SIZE, pa.WORK_SIZE), (255, 255, 255, 255))
    box = (pa.ART_X0, pa.ART_Y0, pa.ART_X0 + pa.ART_SIZE, pa.ART_Y0 + pa.ART_SIZE)

    def load_art(fname: str) -> Image.Image:
        return Image.open(ASSETS / fname).convert("RGBA").crop(box).resize(
            (pa.WORK_SIZE, pa.WORK_SIZE), Image.Resampling.LANCZOS,
        )

    mask_im = load_art("heart_interior_mask.png")
    hint = np.array(mask_im).astype(np.float32)
    hint[..., 0:3] = 248
    hint[..., 3] *= 0.9
    bg.alpha_composite(Image.fromarray(hint.astype(np.uint8), mode="RGBA"))
    bg.alpha_composite(load_art(f"heart_chrome_rim_{cw['id']}_{cw['key']}.png"))
    bg.alpha_composite(load_art(f"fixed_I_My_{cw['id']}_{cw['key']}.png"))
    bg.alpha_composite(render_preview_word(word, cw))
    bg.alpha_composite(load_art(f"stars_chrome_{cw['id']}_{cw['key']}.png"))
    bg.alpha_composite(load_art("sparkles_fx.png"))
    return bg.convert("RGB")


def main() -> None:
    normalize_jsx_crlf()
    tiles = []
    for cw in pa.COLORWAYS:
        rgb = compose_colorway(cw, "Girlfriend")
        tile = rgb.resize((900, 900), Image.Resampling.LANCZOS)
        tile.save(PREVIEWS / f"0{cw['id']}_{cw['key']}_preview.jpg", quality=92)
        tiles.append((cw["label"], tile))
        print("Rendered preview:", cw["label"])

    bf = compose_colorway(pa.COLORWAYS[0], "Boyfriend").resize((900, 900), Image.Resampling.LANCZOS)
    bf.save(PREVIEWS / "05_Test_CustomText_Boyfriend.jpg", quality=92)
    print("Rendered custom-text proof: 05_Test_CustomText_Boyfriend.jpg")

    sheet = Image.new("RGB", (1920, 2060), (255, 255, 255))
    dr = ImageDraw.Draw(sheet)
    try:
        lbl_font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 34)
        hdr_font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 40)
    except Exception:
        lbl_font = ImageFont.load_default()
        hdr_font = lbl_font

    dr.text((960, 46), "I [HEART] MY GIRLFRIEND - 4 COLORWAYS (PSD PREVIEW)", fill=(28, 28, 34), font=hdr_font, anchor="mm")
    positions = [(40, 100), (980, 100), (40, 1070), (980, 1070)]
    for (label, tile), (px, py) in zip(tiles, positions):
        sheet.paste(tile, (px, py))
        dr.text((px + 450, py + 932), label, fill=(55, 55, 64), font=lbl_font, anchor="mm")
    sheet.save(PREVIEWS / "OPTIONS_4_COLORWAYS_SHOWCASE.jpg", quality=92)
    print("Saved OPTIONS_4_COLORWAYS_SHOWCASE.jpg")


if __name__ == "__main__":
    main()
