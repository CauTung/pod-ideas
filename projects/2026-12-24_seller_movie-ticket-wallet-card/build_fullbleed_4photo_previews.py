#!/usr/bin/env python3
"""Build Seller-requested full-bleed 4-photo (2x2) Concept previews over Round 1 studio cards.

Reuses verified Round 1 studio renders (`concept_01.png` & `concept_04.png`) and clean upright
demo couple portraits (`demo_brown_slot1..4.png`) — 0 Nano Banana calls.
Outputs into `02_concepts/full_bleed_v4/`:
  - full_01_1photo_brown.png   (copy of concept_01.png)
  - full_02_4photos_brown.png  (full-bleed 2x2 grid over concept_01 left photo zone)
  - full_03_1photo_silver.png  (copy of concept_04.png)
  - full_04_4photos_silver.png (full-bleed 2x2 monochrome B&W grid over concept_04 left photo zone)
"""

from __future__ import annotations

from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageOps

PROJ = Path(__file__).resolve().parent
CONCEPTS = PROJ / "02_concepts"
OUT_DIR = CONCEPTS / "full_bleed_v4"
DEMOS = PROJ / "03_psd_assets" / "assets" / "demo_photos"
SS = 2  # Supersampling for crisp rounded corners & semicircular notches


def to_studio_bw(im: Image.Image) -> Image.Image:
    """Convert color photo to crisp neutral monochrome matching concept_04.png studio look."""
    g = ImageOps.grayscale(im)
    g = ImageOps.autocontrast(g, cutoff=0.6)
    g = ImageEnhance.Contrast(g).enhance(1.08)
    g = ImageEnhance.Brightness(g).enhance(1.02)
    arr = np.asarray(g, dtype=np.float32)
    # Very slight silver-neutral balance (matching brushed steel tone of concept_04)
    rgb = np.stack(
        [
            np.clip(arr * 0.995 + 2.0, 0, 255),
            np.clip(arr * 1.000 + 2.0, 0, 255),
            np.clip(arr * 1.005 + 3.0, 0, 255),
        ],
        axis=-1,
    ).astype(np.uint8)
    return Image.fromarray(rgb, mode="RGB")


def build_2x2_grid(
    tile_paths: list[Path],
    width: int,
    height: int,
    gutter: int,
    gutter_rgb: Tuple[int, int, int],
    monochrome: bool = False,
) -> Image.Image:
    """Build tight full-bleed 2x2 photo collage with natural headroom framing."""
    grid = Image.new("RGB", (width, height), gutter_rgb)
    # Divide cleanly so left/right and top/bottom tiles match within <=1px
    w_left = (width - gutter) // 2
    w_right = width - gutter - w_left
    h_top = (height - gutter) // 2
    h_bot = height - gutter - h_top

    boxes = [
        (0, 0, w_left, h_top),
        (w_left + gutter, 0, w_right, h_top),
        (0, h_top + gutter, w_left, h_bot),
        (w_left + gutter, h_top + gutter, w_right, h_bot),
    ]
    centerings = [(0.50, 0.30), (0.50, 0.28), (0.48, 0.30), (0.50, 0.32)]

    for tp, (x, y, tw, th), cent in zip(tile_paths, boxes, centerings):
        im = Image.open(tp).convert("RGB")
        if monochrome:
            im = to_studio_bw(im)
        # Mild warm editorial lift on color tiles so they harmonize with concept_01
        else:
            im = ImageEnhance.Contrast(im).enhance(1.04)
        fitted = ImageOps.fit(im, (tw, th), method=Image.LANCZOS, centering=cent)
        grid.paste(fitted, (x, y))
    return grid


def build_card_left_mask(
    width: int,
    height: int,
    corner_r: int,
    notch_cx_local: float,
    notch_top_cy: float,
    notch_bot_cy: float,
    notch_r: float,
) -> Image.Image:
    """Supersampled anti-aliased alpha mask: rounded left corners + straight right + notch cutouts."""
    mw, mh = width * SS, height * SS
    mask = Image.new("L", (mw, mh), 0)
    dr = ImageDraw.Draw(mask)

    # Full rounded rectangle extending right past right edge so right corners stay SQUARE
    dr.rounded_rectangle([0, 0, mw + corner_r * SS * 2, mh], radius=corner_r * SS, fill=255)
    # Subtract top and bottom semicircular tear notches
    nr = notch_r * SS
    ncx = notch_cx_local * SS
    for ncy in (notch_top_cy * SS, notch_bot_cy * SS):
        dr.ellipse([ncx - nr, ncy - nr, ncx + nr, ncy + nr], fill=0)

    return mask.resize((width, height), Image.LANCZOS)


def apply_edge_shading(grid: Image.Image, mask: Image.Image, edge_dark: float = 0.06) -> Image.Image:
    """Subtle top/bottom/left tactile micro-bevel so collage looks physically printed onto the metal card."""
    arr = np.asarray(grid, dtype=np.float32)
    h, w, _ = arr.shape
    shade = np.ones((h, w), dtype=np.float32)
    # Soft 3px inner darkening along top, bottom, left
    for d, mul in ((0, 1.0 - edge_dark), (1, 1.0 - edge_dark * 0.55), (2, 1.0 - edge_dark * 0.25)):
        shade[d, :] = np.minimum(shade[d, :], mul)
        shade[h - 1 - d, :] = np.minimum(shade[h - 1 - d, :], mul * 0.96)
        shade[:, d] = np.minimum(shade[:, d], mul)
    out = np.clip(arr * shade[..., None], 0, 255).astype(np.uint8)
    return Image.fromarray(out, mode="RGB")


def composite_fullbleed(
    base_path: Path,
    out_path: Path,
    x0: int,
    y0: int,
    photo_x1: int,
    y1: int,
    corner_r: int,
    perf_cx: float,
    notch_r: float,
    gutter: int,
    gutter_rgb: Tuple[int, int, int],
    monochrome: bool,
    tile_paths: list[Path],
) -> None:
    base = Image.open(base_path).convert("RGB")
    pw = photo_x1 - x0
    ph = y1 - y0
    grid = build_2x2_grid(tile_paths, pw, ph, gutter=gutter, gutter_rgb=gutter_rgb, monochrome=monochrome)
    mask = build_card_left_mask(
        pw,
        ph,
        corner_r=corner_r,
        notch_cx_local=perf_cx - x0,
        notch_top_cy=0.0,
        notch_bot_cy=float(ph),
        notch_r=notch_r,
    )
    grid = apply_edge_shading(grid, mask, edge_dark=0.06)
    base.paste(grid, (x0, y0), mask)
    base.save(out_path, "PNG", optimize=True)
    print(f"[OK] Saved {out_path.name} (zone=({x0},{y0})->({photo_x1},{y1}), {pw}x{ph}px, mono={monochrome})")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tiles = [DEMOS / f"demo_brown_slot{i}.png" for i in range(1, 5)]
    for tp in tiles:
        if not tp.is_file():
            raise FileNotFoundError(f"Missing demo photo: {tp}")

    # Brown edition (concept_01.png): left=159, top=179, bot=559, perf dash starts ~459, notch center ~462
    composite_fullbleed(
        base_path=CONCEPTS / "concept_01.png",
        out_path=OUT_DIR / "full_02_4photos_brown.png",
        x0=159,
        y0=179,
        photo_x1=459,
        y1=559,
        corner_r=22,
        perf_cx=462.0,
        notch_r=11.5,
        gutter=3,
        gutter_rgb=(242, 234, 224),
        monochrome=False,
        tile_paths=tiles,
    )

    # Silver edition (concept_04.png): left=171, top=184, bot=550, perf dash center ~476 -> photo_x1=475 flush
    composite_fullbleed(
        base_path=CONCEPTS / "concept_04.png",
        out_path=OUT_DIR / "full_04_4photos_silver.png",
        x0=171,
        y0=184,
        photo_x1=475,
        y1=550,
        corner_r=22,
        perf_cx=476.0,
        notch_r=12.0,
        gutter=3,
        gutter_rgb=(223, 226, 230),
        monochrome=True,
        tile_paths=tiles,
    )


if __name__ == "__main__":
    main()
