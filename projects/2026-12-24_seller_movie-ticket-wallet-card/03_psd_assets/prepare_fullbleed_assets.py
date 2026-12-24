#!/usr/bin/env python3
"""Prepare die-cut-clipped full-bleed assets & ES3 manifest strictly inside Printway purple frames.

Extracts exact pixel-accurate FRONT & BACK purple rounded-corner interior masks directly from
`assets/guides_overlay.png` (Printway 1022x1288 @ 300 DPI) so ZERO pixels ever overflow outside
the template's purple die-cut boundary (area outside the rounded cards is 100% transparent).

Outputs into `03_psd_assets/assets/full_bleed/`:
  - front_diecut_mask.png / back_diecut_mask.png  (full-canvas verification masks)
  - mask_fb_1photo.png                            (left half x<=552 clipped to FRONT die-cut)
  - mask_fb_4photos_tl/tr/bl/br.png               (2x2 quadrants inside FRONT die-cut, 6px gutter)
  - gutter_2x2_cream.png / gutter_2x2_silver.png  (left half clipped to FRONT die-cut)
  - bg_brown_stub_fb.png / bg_silver_stub_fb.png  (right half x>=552 clipped to FRONT die-cut)
  - bg_brown_photo_base_fb.png / bg_silver_photo_base_fb.png
  - bg_cream_back_fb.png / bg_silver_back_fb.png  (clipped to BACK die-cut)
  - notches_brown_fb.png / notches_silver_fb.png  (inward-only semicircular notches)
  - demo_fb_brown_1photo.png                      (corner-free interior crop from concept_01.png)
  - fullbleed_manifest.jsxinc                     (ES3 include)
"""

from __future__ import annotations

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

    # Sanity check: closed interior must NOT leak to canvas edges
    if visited[0, :].any() or visited[-1, :].any() or visited[:, 0].any() or visited[:, -1].any():
        raise RuntimeError(f"Flood-fill leaked to canvas edge in y={y0}..{y1}! Purple border not closed.")

    full_mask = np.zeros((H, W), dtype=np.uint8)
    full_mask[y0:y1] = (visited.astype(np.uint8)) * 255
    return full_mask


def save_tight_rgba(rgba_arr: np.ndarray, out_path: Path) -> Tuple[int, int, int, int]:
    im = Image.fromarray(rgba_arr, mode="RGBA")
    bbox = im.getbbox()
    if bbox is None:
        raise RuntimeError(f"Empty RGBA asset generated for {out_path.name}")
    im.crop(bbox).save(out_path, "PNG", optimize=True)
    return bbox


def mask_full_surface(src_path: Path, place_xy: Tuple[int, int], clip_mask: np.ndarray, x_min: int = 0, x_max: int = W) -> np.ndarray:
    """Paste an RGB/RGBA asset onto a full 1022x1288 RGBA canvas and clip strictly to clip_mask & [x_min, x_max)."""
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    src = Image.open(src_path).convert("RGBA")
    canvas.paste(src, place_xy)
    arr = np.array(canvas, dtype=np.uint8)
    allow = clip_mask.copy()
    if x_min > 0:
        allow[:, :x_min] = 0
    if x_max < W:
        allow[:, x_max:] = 0
    arr[..., 3] = ((arr[..., 3].astype(np.uint16) * allow.astype(np.uint16)) // 255).astype(np.uint8)
    return arr


def build_clipped_mask_rgba(clip_mask: np.ndarray, x0: int, y0: int, x1: int, y1: int) -> np.ndarray:
    """Create solid white RGBA rectangle [x0:x1, y0:y1] intersected with clip_mask."""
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
    """Smooth 2x-supersampled semicircular tear notches clipped strictly INSIDE FRONT die-cut."""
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

    # 3. Clipped 2x2 gutter backing layers
    gc_box = save_tight_rgba(
        build_clipped_color_rgba((242, 234, 224), front_mask, fx0, fy0, PERF_X, fy1),
        FB_DIR / "gutter_2x2_cream.png",
    )
    gs_box = save_tight_rgba(
        build_clipped_color_rgba((223, 226, 230), front_mask, fx0, fy0, PERF_X, fy1),
        FB_DIR / "gutter_2x2_silver.png",
    )

    # 4. Clipped FRONT & BACK background surfaces (transparent outside purple die-cut!)
    br_stub_box = save_tight_rgba(
        mask_full_surface(ASSETS / "bg_brown_stub_front.png", (PERF_X, 0), front_mask, x_min=PERF_X, x_max=W),
        FB_DIR / "bg_brown_stub_fb.png",
    )
    si_stub_box = save_tight_rgba(
        mask_full_surface(ASSETS / "bg_silver_stub_front.png", (PERF_X, 0), front_mask, x_min=PERF_X, x_max=W),
        FB_DIR / "bg_silver_stub_fb.png",
    )
    br_base_box = save_tight_rgba(
        mask_full_surface(ASSETS / "bg_brown_photo_base.png", (0, 0), front_mask, x_min=0, x_max=PERF_X),
        FB_DIR / "bg_brown_photo_base_fb.png",
    )
    si_base_box = save_tight_rgba(
        mask_full_surface(ASSETS / "bg_silver_full_front.png", (0, 0), front_mask, x_min=0, x_max=PERF_X),
        FB_DIR / "bg_silver_photo_base_fb.png",
    )
    cr_back_box = save_tight_rgba(
        mask_full_surface(ASSETS / "bg_cream_back.png", (0, HALF_H), back_mask),
        FB_DIR / "bg_cream_back_fb.png",
    )
    si_back_box = save_tight_rgba(
        mask_full_surface(ASSETS / "bg_silver_back.png", (0, HALF_H), back_mask),
        FB_DIR / "bg_silver_back_fb.png",
    )

    # 5. Inward-only semicircular tear notches strictly inside FRONT purple die-cut
    nb_box = build_inward_notches((244, 236, 222, 235), fy0, fy1, front_mask, FB_DIR / "notches_brown_fb.png")
    ns_box = build_inward_notches((255, 255, 255, 235), fy0, fy1, front_mask, FB_DIR / "notches_silver_fb.png")

    # 6. Corner-free interior crop of Brown 1-photo from concept_01.png
    c1 = Image.open(CONCEPT_01).convert("RGB")
    c1.crop((162, 202, 456, 536)).save(FB_DIR / "demo_fb_brown_1photo.png", "PNG", optimize=True)

    # 7. Write ES3 manifest
    lines = [
        "// Auto-generated by prepare_fullbleed_assets.py — DO NOT EDIT MANUALLY",
        "var FULLBLEED_MANIFEST = {",
        f"  frontInterior: [{fx0}, {fy0}, {fx1}, {fy1}],",
        f"  backInterior: [{bx0}, {by0}, {bx1}, {by1}],",
        f"  slot1Full: [{s1_box[0]}, {s1_box[1]}, {s1_box[2]}, {s1_box[3]}],",
        f"  gutterCreamPos: [{gc_box[0]}, {gc_box[1]}],",
        f"  gutterSilverPos: [{gs_box[0]}, {gs_box[1]}],",
        f"  brownStubPos: [{br_stub_box[0]}, {br_stub_box[1]}],",
        f"  silverStubPos: [{si_stub_box[0]}, {si_stub_box[1]}],",
        f"  brownPhotoBasePos: [{br_base_box[0]}, {br_base_box[1]}],",
        f"  silverPhotoBasePos: [{si_base_box[0]}, {si_base_box[1]}],",
        f"  creamBackPos: [{cr_back_box[0]}, {cr_back_box[1]}],",
        f"  silverBackPos: [{si_back_box[0]}, {si_back_box[1]}],",
        f"  notchesBrownPos: [{nb_box[0]}, {nb_box[1]}],",
        f"  notchesSilverPos: [{ns_box[0]}, {ns_box[1]}],",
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
    print(f"[DONE] Saved die-cut-clipped full-bleed assets to {FB_DIR}")
    for fname, x0, y0, x1, y1 in slot_boxes:
        print(f"  - {fname}: [{x0}, {y0}, {x1}, {y1}] ({x1 - x0}x{y1 - y0})")


if __name__ == "__main__":
    main()
