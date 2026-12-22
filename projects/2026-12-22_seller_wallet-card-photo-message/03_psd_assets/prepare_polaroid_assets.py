"""Generate pixel-exact, supersampled Minimalist Polaroid assets & clipping masks
for Printway 3.35" x 2.1" 2-sided metal wallet insert cards (1022 x 1288 px @ 300 DPI).

Generates clean technical Polaroid paper cards (#F6F3EC warm antique ivory with crisp
1.5px #D4CFC3 paper edge and 1px #E0DBD0 inner photo bevel — zero outer blurry halo
for crisp Printway UV printing), exact photo Clipping Mask PNGs, a whisper-thin white
outline heart (heart_thin_white.png), and polaroid_spec.json inside assets/polaroid/.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

from PIL import Image, ImageDraw

CANVAS_W = 1022
CANVAS_H = 1288
SS = 4  # 4x supersampling for crisp anti-aliased rotated edges

PAPER_FILL = (239, 229, 209, 255)      # #EFE5D1 warm vintage photo paper cream
PAPER_EDGE = (199, 184, 154, 255)      # #C7B89A crisp warm-taupe paper edge (pops on black/silver/gold)
INNER_EDGE = (212, 198, 170, 255)      # #D4C6AA subtle inner rounded photo recess
MASK_FILL = (210, 214, 220, 255)       # Neutral opaque clipping mask base


def _draw_polaroid_card_and_mask(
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
) -> Tuple[Image.Image, Image.Image, Tuple[int, int, int, int]]:
    """Render a single Polaroid paper card and its exact photo window clipping mask
    onto full 1022x1288 RGBA canvases. Returns (paper_rgba, mask_rgba, mask_bbox).
    """
    lw = card_w * SS
    lh = card_h * SS
    pad_rot = int(math.hypot(lw, lh)) + 32

    local_paper = Image.new("RGBA", (pad_rot, pad_rot), (0, 0, 0, 0))
    local_mask = Image.new("RGBA", (pad_rot, pad_rot), (0, 0, 0, 0))
    ox = (pad_rot - lw) // 2
    oy = (pad_rot - lh) // 2

    dp = ImageDraw.Draw(local_paper)
    dm = ImageDraw.Draw(local_mask)

    radius = int(round(outer_radius * SS))
    in_radius = int(round(inner_radius * SS))
    edge_w = max(1, int(round(1.5 * SS)))
    dp.rounded_rectangle(
        (ox, oy, ox + lw - 1, oy + lh - 1),
        radius=radius,
        fill=PAPER_FILL,
        outline=PAPER_EDGE,
        width=edge_w,
    )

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

    if abs(angle_deg) > 1e-4:
        # PIL rotates counter-clockwise for positive angles; negate so +deg = clockwise
        local_paper = local_paper.rotate(-angle_deg, resample=Image.BICUBIC, expand=False)
        local_mask = local_mask.rotate(-angle_deg, resample=Image.BICUBIC, expand=False)

    small_sz = (pad_rot // SS, pad_rot // SS)
    paper_1x = local_paper.resize(small_sz, Image.LANCZOS)
    mask_1x = local_mask.resize(small_sz, Image.LANCZOS)

    full_paper = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    full_mask = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    px = int(round(cx - small_sz[0] / 2.0))
    py = int(round(cy - small_sz[1] / 2.0))
    full_paper.alpha_composite(paper_1x, (px, py))
    full_mask.alpha_composite(mask_1x, (px, py))

    bbox = full_mask.getbbox() or (0, 0, CANVAS_W, CANVAS_H)
    return full_paper, full_mask, bbox


def _build_minimal_heart(size: int = 128) -> Image.Image:
    """Create a whisper-thin, crisp white outline heart (supersampled)."""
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

    min_x = min(p[0] for p in pts)
    max_x = max(p[0] for p in pts)
    min_y = min(p[1] for p in pts)
    max_y = max(p[1] for p in pts)
    span = max(max_x - min_x, max_y - min_y)
    margin = s * 0.14
    scale = (s - 2.0 * margin) / span
    cx = (min_x + max_x) / 2.0
    cy = (min_y + max_y) / 2.0

    mapped = [((x - cx) * scale + s / 2.0, (y - cy) * scale + s / 2.0) for x, y in pts]
    heart_color = (244, 236, 224, 255)  # #F4ECE0 warm ivory
    stroke_w = max(2, int(round(size * 0.065 * SS)))
    draw.line(mapped, fill=heart_color, width=stroke_w, joint="curve")
    r = stroke_w / 2.0
    for x, y in mapped[::4]:
        draw.ellipse((x - r, y - r, x + r, y + r), fill=heart_color)

    return im.resize((size, size), Image.LANCZOS)


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    out_dir = base_dir / "assets" / "polaroid"
    out_dir.mkdir(parents=True, exist_ok=True)

    heart_im = _build_minimal_heart(128)
    heart_im.save(out_dir / "heart_thin_white.png", "PNG", optimize=True)

    layouts: Dict[str, List[Dict[str, Any]]] = {
        # P01: Classic centered horizontal Polaroid (text sits cleanly on the vintage cream bottom chin)
        "1_Photo": [
            {
                "n": 1, "cx": 511, "cy": 321,
                "w": 824, "h": 546,
                "pad_side": 24, "pad_top": 24, "pad_bottom": 124,
                "angle": 0.0,
                "outer_r": 24.0, "inner_r": 14.0,
            }
        ],
        # P03: Two airy mini Polaroids side by side (text sits on open brushed metal below)
        "2_Photos": [
            {
                "n": 1, "cx": 284, "cy": 258,
                "w": 392, "h": 390,
                "pad_side": 16, "pad_top": 16, "pad_bottom": 68,
                "angle": -1.5,
                "outer_r": 18.0, "inner_r": 11.0,
            },
            {
                "n": 2, "cx": 738, "cy": 258,
                "w": 392, "h": 390,
                "pad_side": 16, "pad_top": 16, "pad_bottom": 68,
                "angle": 1.5,
                "outer_r": 18.0, "inner_r": 11.0,
            },
        ],
        # 4 portrait mini Polaroids in one airy row (big clear faces, zero corner tabs)
        "4_Photos": [
            {
                "n": 1, "cx": 160, "cy": 262,
                "w": 216, "h": 318,
                "pad_side": 10, "pad_top": 10, "pad_bottom": 58,
                "angle": -1.8,
                "outer_r": 14.0, "inner_r": 9.0,
            },
            {
                "n": 2, "cx": 394, "cy": 256,
                "w": 216, "h": 318,
                "pad_side": 10, "pad_top": 10, "pad_bottom": 58,
                "angle": 1.2,
                "outer_r": 14.0, "inner_r": 9.0,
            },
            {
                "n": 3, "cx": 628, "cy": 262,
                "w": 216, "h": 318,
                "pad_side": 10, "pad_top": 10, "pad_bottom": 58,
                "angle": -1.2,
                "outer_r": 14.0, "inner_r": 9.0,
            },
            {
                "n": 4, "cx": 862, "cy": 256,
                "w": 216, "h": 318,
                "pad_side": 10, "pad_top": 10, "pad_bottom": 58,
                "angle": 1.8,
                "outer_r": 14.0, "inner_r": 9.0,
            },
        ],
        # 6 neat mini Polaroids (2 rows x 3 cols)
        "6_Photos": [
            {"n": 1, "cx": 205, "cy": 146, "w": 280, "h": 196, "pad_side": 10, "pad_top": 10, "pad_bottom": 36, "angle": 0.0, "outer_r": 13.0, "inner_r": 8.0},
            {"n": 2, "cx": 511, "cy": 146, "w": 280, "h": 196, "pad_side": 10, "pad_top": 10, "pad_bottom": 36, "angle": 0.0, "outer_r": 13.0, "inner_r": 8.0},
            {"n": 3, "cx": 817, "cy": 146, "w": 280, "h": 196, "pad_side": 10, "pad_top": 10, "pad_bottom": 36, "angle": 0.0, "outer_r": 13.0, "inner_r": 8.0},
            {"n": 4, "cx": 205, "cy": 364, "w": 280, "h": 196, "pad_side": 10, "pad_top": 10, "pad_bottom": 36, "angle": 0.0, "outer_r": 13.0, "inner_r": 8.0},
            {"n": 5, "cx": 511, "cy": 364, "w": 280, "h": 196, "pad_side": 10, "pad_top": 10, "pad_bottom": 36, "angle": 0.0, "outer_r": 13.0, "inner_r": 8.0},
            {"n": 6, "cx": 817, "cy": 364, "w": 280, "h": 196, "pad_side": 10, "pad_top": 10, "pad_bottom": 36, "angle": 0.0, "outer_r": 13.0, "inner_r": 8.0},
        ],
        # P02: Editorial Side-Split Polaroid (left tilted Polaroid + generous right metal text)
        "SideSplit_1_Photo": [
            {
                "n": 1, "cx": 304, "cy": 322,
                "w": 456, "h": 506,
                "pad_side": 20, "pad_top": 20, "pad_bottom": 102,
                "angle": -2.0,
                "outer_r": 20.0, "inner_r": 12.0,
            }
        ],
    }

    spec: Dict[str, Any] = {"canvas": [CANVAS_W, CANVAS_H], "dpi": 300, "layouts": {}}

    for layout_name, cards in layouts.items():
        combined_paper = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
        slots_meta: List[Dict[str, Any]] = []
        for c in cards:
            paper_im, mask_im, bbox = _draw_polaroid_card_and_mask(
                cx=c["cx"], cy=c["cy"],
                card_w=c["w"], card_h=c["h"],
                pad_side=c["pad_side"], pad_top=c["pad_top"], pad_bottom=c["pad_bottom"],
                angle_deg=c["angle"],
                outer_radius=c["outer_r"],
                inner_radius=c["inner_r"],
            )
            combined_paper.alpha_composite(paper_im)
            mask_fname = f"mask_{layout_name}_{c['n']}.png"
            mask_im.save(out_dir / mask_fname, "PNG", optimize=True)
            slots_meta.append({
                "n": c["n"],
                "mask_file": mask_fname,
                "bbox": list(bbox),
                "angle": c["angle"],
            })

        paper_fname = f"paper_{layout_name}.png"
        combined_paper.save(out_dir / paper_fname, "PNG", optimize=True)
        spec["layouts"][layout_name] = {
            "paper_file": paper_fname,
            "slots": slots_meta,
        }
        print(f"[POLAROID] Generated {paper_fname} + {len(slots_meta)} mask(s)")

    spec_path = out_dir / "polaroid_spec.json"
    spec_path.write_text(json.dumps(spec, indent=2), encoding="utf-8")
    print(f"[SPEC] Saved {spec_path}")


if __name__ == "__main__":
    main()
