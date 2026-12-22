"""Generate pixel-exact, supersampled Minimalist Vintage Polaroid assets for
Printway 3.35" x 2.1" 2-sided metal wallet insert cards (1022 x 1288 px @ 300 DPI).

Generates per-card assets (for true Z-ordered overlapping collages in Photoshop):
  - paper_<layout>_<n>.png   : Warm vintage cream Polaroid paper (#EFE5D1) with crisp rim
  - mask_<layout>_<n>.png    : Rounded inner photo-window clipping mask
  - tabs_<layout>_<n>.png    : 4 copper photo-mount corner tabs (#D68F5E / #B06C3E)
Plus back-side copper accent PNGs:
  - back_corner_brackets_copper.png : 4 minimalist L-brackets (#D68F5E)
  - heart_thin_copper.png           : Matching whisper-thin outline heart (#D68F5E)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

from PIL import Image, ImageChops, ImageDraw

CANVAS_W = 1022
CANVAS_H = 1288
SS = 4  # 4x supersampling for crisp anti-aliased rotated edges

# Warm vintage cream paper palette
PAPER_FILL = (239, 229, 209, 255)   # #EFE5D1 warm vintage photo paper cream
PAPER_EDGE = (192, 175, 142, 255)   # #C0AF8E crisp warm-taupe edge (separates overlapping cards cleanly)
INNER_EDGE = (212, 198, 170, 255)   # #D4C6AA subtle inner rounded photo recess
MASK_FILL = (210, 214, 220, 255)    # Neutral opaque clipping mask base

# Warm copper-amber accent palette (matches reference)
COPPER_FILL = (214, 143, 94, 255)   # #D68F5E
COPPER_EDGE = (176, 108, 62, 255)   # #B06C3E


def _draw_polaroid_card_assets(
    cx: float,
    cy: float,
    card_w: int,
    card_h: int,
    pad_side: int,
    pad_top: int,
    pad_bottom: int,
    angle_deg: float,
    outer_radius: float,
    inner_radius: float,
    tab_len: float,
) -> Tuple[Image.Image, Image.Image, Image.Image, Tuple[int, int, int, int]]:
    """Render paper, clipping mask, and copper corner tabs for ONE Polaroid card
    onto full 1022x1288 RGBA canvases. Returns (paper_rgba, mask_rgba, tabs_rgba, mask_bbox).
    """
    lw = card_w * SS
    lh = card_h * SS
    pad_rot = int(math.hypot(lw, lh)) + 48

    local_paper = Image.new("RGBA", (pad_rot, pad_rot), (0, 0, 0, 0))
    local_mask = Image.new("RGBA", (pad_rot, pad_rot), (0, 0, 0, 0))
    local_silhouette = Image.new("L", (pad_rot, pad_rot), 0)
    local_tabs = Image.new("RGBA", (pad_rot, pad_rot), (0, 0, 0, 0))

    ox = (pad_rot - lw) // 2
    oy = (pad_rot - lh) // 2
    x0, y0 = ox, oy
    x1, y1 = ox + lw - 1, oy + lh - 1

    dp = ImageDraw.Draw(local_paper)
    dm = ImageDraw.Draw(local_mask)
    ds = ImageDraw.Draw(local_silhouette)
    dt = ImageDraw.Draw(local_tabs)

    radius = int(round(outer_radius * SS))
    in_radius = int(round(inner_radius * SS))
    edge_w = max(1, int(round(1.6 * SS)))

    # Paper silhouette mask (for clipping corner tabs strictly to rounded corners)
    ds.rounded_rectangle((x0, y0, x1, y1), radius=radius, fill=255)

    # Polaroid paper card
    dp.rounded_rectangle(
        (x0, y0, x1, y1),
        radius=radius,
        fill=PAPER_FILL,
        outline=PAPER_EDGE,
        width=edge_w,
    )

    # Rounded inner photo recess & clipping mask
    wx0 = ox + pad_side * SS
    wy0 = oy + pad_top * SS
    wx1 = ox + (card_w - pad_side) * SS - 1
    wy1 = oy + (card_h - pad_bottom) * SS - 1

    dp.rounded_rectangle(
        (wx0 - SS, wy0 - SS, wx1 + SS, wy1 + SS),
        radius=in_radius + SS,
        outline=INNER_EDGE,
        width=max(1, SS),
    )
    dm.rounded_rectangle((wx0, wy0, wx1, wy1), radius=in_radius, fill=MASK_FILL)

    # 4 copper photo-mount corner triangles hugging the outer rounded corners
    tl = int(round(tab_len * SS))
    fold_w = max(1, int(round(1.2 * SS)))
    corners = [
        # Top-left
        ([(x0, y0), (x0 + tl, y0), (x0, y0 + tl)], (x0 + tl, y0), (x0, y0 + tl)),
        # Top-right
        ([(x1, y0), (x1 - tl, y0), (x1, y0 + tl)], (x1 - tl, y0), (x1, y0 + tl)),
        # Bottom-left
        ([(x0, y1), (x0 + tl, y1), (x0, y1 - tl)], (x0 + tl, y1), (x0, y1 - tl)),
        # Bottom-right
        ([(x1, y1), (x1 - tl, y1), (x1, y1 - tl)], (x1 - tl, y1), (x1, y1 - tl)),
    ]
    for poly, p_a, p_b in corners:
        dt.polygon(poly, fill=COPPER_FILL)
        dt.line([p_a, p_b], fill=COPPER_EDGE, width=fold_w)

    # Clip tabs strictly inside the rounded paper silhouette
    t_r, t_g, t_b, t_a = local_tabs.split()
    t_a = ImageChops.multiply(t_a, local_silhouette)
    local_tabs = Image.merge("RGBA", (t_r, t_g, t_b, t_a))

    if abs(angle_deg) > 1e-4:
        local_paper = local_paper.rotate(-angle_deg, resample=Image.BICUBIC, expand=False)
        local_mask = local_mask.rotate(-angle_deg, resample=Image.BICUBIC, expand=False)
        local_tabs = local_tabs.rotate(-angle_deg, resample=Image.BICUBIC, expand=False)

    small_sz = (pad_rot // SS, pad_rot // SS)
    paper_1x = local_paper.resize(small_sz, Image.LANCZOS)
    mask_1x = local_mask.resize(small_sz, Image.LANCZOS)
    tabs_1x = local_tabs.resize(small_sz, Image.LANCZOS)

    px = int(round(cx - small_sz[0] / 2.0))
    py = int(round(cy - small_sz[1] / 2.0))

    full_paper = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    full_mask = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    full_tabs = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))

    full_paper.alpha_composite(paper_1x, (px, py))
    full_mask.alpha_composite(mask_1x, (px, py))
    full_tabs.alpha_composite(tabs_1x, (px, py))

    bbox = full_mask.getbbox() or (0, 0, CANVAS_W, CANVAS_H)
    return full_paper, full_mask, full_tabs, bbox


def _build_minimal_heart(color_rgba: Tuple[int, int, int, int], size: int = 128) -> Image.Image:
    """Create a whisper-thin, crisp outline heart (supersampled)."""
    s = size * SS
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)

    pts: List[Tuple[float, float]] = []
    steps = 360
    for i in range(steps + 1):
        t = (2.0 * math.pi * i) / steps
        x = 16.0 * (math.sin(t) ** 3)
        y = -(
            13.0 * math.cos(t)
            - 5.0 * math.cos(2.0 * t)
            - 2.0 * math.cos(3.0 * t)
            - math.cos(4.0 * t)
        )
        pts.append((x, y))

    min_x, max_x = min(p[0] for p in pts), max(p[0] for p in pts)
    min_y, max_y = min(p[1] for p in pts), max(p[1] for p in pts)
    span = max(max_x - min_x, max_y - min_y)
    margin = s * 0.14
    scale = (s - 2.0 * margin) / span
    cx = (min_x + max_x) / 2.0
    cy = (min_y + max_y) / 2.0

    mapped = [((x - cx) * scale + s / 2.0, (y - cy) * scale + s / 2.0) for x, y in pts]
    stroke_w = max(2, int(round(size * 0.068 * SS)))
    draw.line(mapped, fill=color_rgba, width=stroke_w, joint="curve")
    r = stroke_w / 2.0
    for x, y in mapped[::4]:
        draw.ellipse((x - r, y - r, x + r, y + r), fill=color_rgba)

    return im.resize((size, size), Image.LANCZOS)


def _build_back_corner_brackets(color_rgba: Tuple[int, int, int, int]) -> Image.Image:
    """Create 4 crisp minimalist L-shaped viewfinder corner brackets on the Back card."""
    w, h = CANVAS_W * SS, CANVAS_H * SS
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)

    x0, x1 = 76 * SS, 946 * SS
    y0, y1 = 716 * SS, 1212 * SS
    arm = 48 * SS
    t = 4 * SS

    # Top-left
    draw.rectangle((x0, y0, x0 + arm, y0 + t), fill=color_rgba)
    draw.rectangle((x0, y0, x0 + t, y0 + arm), fill=color_rgba)
    # Top-right
    draw.rectangle((x1 - arm, y0, x1, y0 + t), fill=color_rgba)
    draw.rectangle((x1 - t, y0, x1, y0 + arm), fill=color_rgba)
    # Bottom-left
    draw.rectangle((x0, y1 - t, x0 + arm, y1), fill=color_rgba)
    draw.rectangle((x0, y1 - arm, x0 + t, y1), fill=color_rgba)
    # Bottom-right
    draw.rectangle((x1 - arm, y1 - t, x1, y1), fill=color_rgba)
    draw.rectangle((x1 - t, y1 - arm, x1, y1), fill=color_rgba)

    return im.resize((CANVAS_W, CANVAS_H), Image.LANCZOS)


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    out_dir = base_dir / "assets" / "polaroid"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Remove stale merged paper_*.png / old heart_thin_white.png so folder stays tidy
    for old_name in (
        "paper_1_Photo.png",
        "paper_2_Photos.png",
        "paper_4_Photos.png",
        "paper_6_Photos.png",
        "paper_SideSplit_1_Photo.png",
        "heart_thin_white.png",
    ):
        old_p = out_dir / old_name
        if old_p.exists():
            old_p.unlink()

    _build_minimal_heart(COPPER_FILL, 128).save(out_dir / "heart_thin_copper.png", "PNG", optimize=True)
    _build_back_corner_brackets(COPPER_FILL).save(out_dir / "back_corner_brackets_copper.png", "PNG", optimize=True)

    # Cards are listed in EXACT Z-order (first = bottom-most, last = top-most)
    layouts: Dict[str, List[Dict[str, Any]]] = {
        # P01: Classic centered horizontal Polaroid (text sits on vintage cream chin)
        "1_Photo": [
            {
                "n": 1, "cx": 511, "cy": 321,
                "w": 824, "h": 546,
                "pad_side": 24, "pad_top": 24, "pad_bottom": 124,
                "angle": 0.0,
                "outer_r": 24.0, "inner_r": 14.0, "tab_len": 42.0,
            }
        ],
        # P02: Editorial Side-Split Polaroid (left tilted Polaroid + right open metal text)
        "SideSplit_1_Photo": [
            {
                "n": 1, "cx": 304, "cy": 322,
                "w": 456, "h": 506,
                "pad_side": 20, "pad_top": 20, "pad_bottom": 102,
                "angle": -2.0,
                "outer_r": 20.0, "inner_r": 12.0, "tab_len": 34.0,
            }
        ],
        # P03: Two gently angled Polaroids (text sits on open brushed metal below)
        "2_Photos": [
            {
                "n": 1, "cx": 302, "cy": 252,
                "w": 412, "h": 384,
                "pad_side": 16, "pad_top": 16, "pad_bottom": 64,
                "angle": -2.8,
                "outer_r": 18.0, "inner_r": 11.0, "tab_len": 30.0,
            },
            {
                "n": 2, "cx": 720, "cy": 262,
                "w": 412, "h": 384,
                "pad_side": 16, "pad_top": 16, "pad_bottom": 64,
                "angle": 2.4,
                "outer_r": 18.0, "inner_r": 11.0, "tab_len": 30.0,
            },
        ],
        # 4_Photos: Organic overlapping row like reference V2-04 (bottom-to-top Z-order: 2, 1, 4, 3)
        "4_Photos": [
            {
                "n": 2, "cx": 394, "cy": 268,
                "w": 234, "h": 312,
                "pad_side": 11, "pad_top": 10, "pad_bottom": 54,
                "angle": 2.6,
                "outer_r": 14.0, "inner_r": 9.0, "tab_len": 25.0,
            },
            {
                "n": 1, "cx": 168, "cy": 236,
                "w": 234, "h": 312,
                "pad_side": 11, "pad_top": 10, "pad_bottom": 54,
                "angle": -3.8,
                "outer_r": 14.0, "inner_r": 9.0, "tab_len": 25.0,
            },
            {
                "n": 4, "cx": 854, "cy": 264,
                "w": 234, "h": 312,
                "pad_side": 11, "pad_top": 10, "pad_bottom": 54,
                "angle": 3.8,
                "outer_r": 14.0, "inner_r": 9.0, "tab_len": 25.0,
            },
            {
                "n": 3, "cx": 626, "cy": 230,
                "w": 234, "h": 312,
                "pad_side": 11, "pad_top": 10, "pad_bottom": 54,
                "angle": -2.4,
                "outer_r": 14.0, "inner_r": 9.0, "tab_len": 25.0,
            },
        ],
        # 6_Photos: Organic overlapping 2-row scattered collage (faces stay completely clear!)
        # Bottom-to-top Z-order: 2, 1, 3, 4, 6, 5
        "6_Photos": [
            {
                "n": 2, "cx": 511, "cy": 140,
                "w": 304, "h": 218,
                "pad_side": 12, "pad_top": 10, "pad_bottom": 36,
                "angle": 2.4,
                "outer_r": 13.0, "inner_r": 8.0, "tab_len": 22.0,
            },
            {
                "n": 1, "cx": 210, "cy": 152,
                "w": 304, "h": 218,
                "pad_side": 12, "pad_top": 10, "pad_bottom": 36,
                "angle": -3.8,
                "outer_r": 13.0, "inner_r": 8.0, "tab_len": 22.0,
            },
            {
                "n": 3, "cx": 810, "cy": 154,
                "w": 304, "h": 218,
                "pad_side": 12, "pad_top": 10, "pad_bottom": 36,
                "angle": -3.2,
                "outer_r": 13.0, "inner_r": 8.0, "tab_len": 22.0,
            },
            {
                "n": 4, "cx": 220, "cy": 356,
                "w": 304, "h": 218,
                "pad_side": 12, "pad_top": 10, "pad_bottom": 36,
                "angle": 3.4,
                "outer_r": 13.0, "inner_r": 8.0, "tab_len": 22.0,
            },
            {
                "n": 6, "cx": 804, "cy": 358,
                "w": 304, "h": 218,
                "pad_side": 12, "pad_top": 10, "pad_bottom": 36,
                "angle": 3.6,
                "outer_r": 13.0, "inner_r": 8.0, "tab_len": 22.0,
            },
            {
                "n": 5, "cx": 514, "cy": 346,
                "w": 304, "h": 218,
                "pad_side": 12, "pad_top": 10, "pad_bottom": 36,
                "angle": -2.6,
                "outer_r": 13.0, "inner_r": 8.0, "tab_len": 22.0,
            },
        ],
    }

    spec: Dict[str, Any] = {"canvas": [CANVAS_W, CANVAS_H], "dpi": 300, "layouts": {}}

    for layout_name, cards in layouts.items():
        slots_meta: List[Dict[str, Any]] = []
        for c in cards:
            paper_im, mask_im, tabs_im, bbox = _draw_polaroid_card_assets(
                cx=c["cx"], cy=c["cy"],
                card_w=c["w"], card_h=c["h"],
                pad_side=c["pad_side"], pad_top=c["pad_top"], pad_bottom=c["pad_bottom"],
                angle_deg=c["angle"],
                outer_radius=c["outer_r"],
                inner_radius=c["inner_r"],
                tab_len=c["tab_len"],
            )
            n = c["n"]
            paper_fn = f"paper_{layout_name}_{n}.png"
            mask_fn = f"mask_{layout_name}_{n}.png"
            tabs_fn = f"tabs_{layout_name}_{n}.png"
            paper_im.save(out_dir / paper_fn, "PNG", optimize=True)
            mask_im.save(out_dir / mask_fn, "PNG", optimize=True)
            tabs_im.save(out_dir / tabs_fn, "PNG", optimize=True)
            slots_meta.append({
                "n": n,
                "paper_file": paper_fn,
                "mask_file": mask_fn,
                "tabs_file": tabs_fn,
                "bbox": list(bbox),
                "angle": c["angle"],
            })

        spec["layouts"][layout_name] = {"slots": slots_meta}
        print(f"[POLAROID] Generated {layout_name}: {len(slots_meta)} overlapping card(s) with copper tabs")

    spec_path = out_dir / "polaroid_spec.json"
    spec_path.write_text(json.dumps(spec, indent=2), encoding="utf-8")
    print(f"[SPEC] Saved {spec_path}")


if __name__ == "__main__":
    main()
