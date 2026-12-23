"""Generate pixel-exact, supersampled Clean Retro 35mm Filmstrip (R01) RGBA assets
for Printway 3.35" x 2.1" 2-sided metal wallet insert cards (1022 x 1288 px @ 300 DPI).

Outputs into ./assets/filmstrip_r01/:
  - strip_1_Photo.png, strip_2_Photos.png, strip_4_Photos.png, strip_6_Photos.png
  - mask_1_Photo_1.png, mask_2_Photos_1..2.png, mask_4_Photos_1..4.png, mask_6_Photos_1..6.png
  - back_sprocket_ticks.png
  - heart_thin_dark.png
  - filmstrip_r01_spec.json

Design rules:
  - Pure architectural 35mm filmstrip ribbon(s) in dark charcoal #14171C.
  - ZERO brand names, ZERO fake codes/numbers.
  - Transparent sprocket holes and photo windows (alpha = 0) so real metal shows through.
  - Clipping masks are +2 px larger on every edge than the strip cutout to prevent light hairline seams.
  - Rotation sign convention (Photoshop ExtendScript): negative = counter-clockwise
    (left side lower, right side higher). In Pillow we rotate by -angle_deg.
  - Front assets strictly clipped to y = 0..644; Back assets strictly clipped to y = 644..1288.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List, Tuple

from PIL import Image, ImageDraw

CANVAS_W = 1022
CANVAS_H = 1288
FRONT_H = 644
SS = 4  # 4x supersampling for crisp anti-aliased edges

INK_RGBA = (20, 23, 28, 255)      # #14171C dark charcoal ink (default for Silver & Gold)
MASK_FILL = (210, 214, 220, 255)  # Neutral opaque clipping mask base

CENTER_X = 511.0
CENTER_Y = 326.0
RIBBON_W = 1220
MASK_PAD = 2  # +2 px on every edge beyond window cutout (zero hairline seam)


def _clip_to_front(img: Image.Image) -> Image.Image:
    """Ensure zero alpha pixels bleed into BACK (y >= FRONT_H)."""
    arr_clear = Image.new("RGBA", (CANVAS_W, CANVAS_H - FRONT_H), (0, 0, 0, 0))
    out = img.copy()
    out.paste(arr_clear, (0, FRONT_H))
    return out


def _clip_to_back(img: Image.Image) -> Image.Image:
    """Ensure zero alpha pixels bleed into FRONT (y < FRONT_H)."""
    arr_clear = Image.new("RGBA", (CANVAS_W, FRONT_H), (0, 0, 0, 0))
    out = img.copy()
    out.paste(arr_clear, (0, 0))
    return out


def _rotate_and_paste(
    local_ss: Image.Image,
    angle_deg: float,
    target_cx: float,
    target_cy: float,
) -> Image.Image:
    """Rotate a 4x-supersampled local RGBA canvas around its center by Photoshop's angle_deg
    (Pillow uses CCW-positive, Photoshop uses CW-positive -> pass -angle_deg), downsample
    with LANCZOS, and composite onto a full 1022x1288 RGBA canvas centered at (target_cx, target_cy).
    """
    if abs(angle_deg) > 1e-4:
        local_ss = local_ss.rotate(-angle_deg, resample=Image.BICUBIC, expand=False)
    small_w = local_ss.width // SS
    small_h = local_ss.height // SS
    resized = local_ss.resize((small_w, small_h), Image.LANCZOS)
    px = int(round(target_cx - small_w / 2.0))
    py = int(round(target_cy - small_h / 2.0))
    full = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    full.alpha_composite(resized, (px, py))
    return full


def _build_layout_assets(cfg: Dict[str, Any]) -> Tuple[Image.Image, List[Tuple[int, Image.Image, Dict[str, Any]]]]:
    """Render one layout's combined tilted filmstrip ribbon AND individual rotated photo masks."""
    strips: List[Dict[str, Any]] = cfg["strips"]
    angle_deg: float = cfg["angle_deg"]
    strip_h: int = cfg["strip_h"]
    rail_h: int = cfg["rail_h"]
    photo_h: int = cfg["photo_h"]
    sprocket_w: int = cfg["sprocket_w"]
    sprocket_h: int = cfg["sprocket_h"]
    sprocket_r: float = cfg["sprocket_r"]
    sprocket_pitch: int = cfg["sprocket_pitch"]
    slot_w: int = cfg["slot_w"]
    slot_gap: int = cfg["slot_gap"]
    slot_r: float = cfg["slot_r"]
    slots_per_strip: int = cfg["slots_per_strip"]

    # Determine bounding box of unrotated strip stack centered around (CENTER_X, CENTER_Y)
    min_y = min(s["cy"] - strip_h / 2.0 for s in strips)
    max_y = max(s["cy"] + strip_h / 2.0 for s in strips)
    stack_h = int(round(max_y - min_y))
    stack_cy = (min_y + max_y) / 2.0

    # Local supersampled canvas large enough for full rotated diagonal
    diag = int(math.ceil(math.hypot(RIBBON_W, stack_h))) + 64
    # Ensure divisible by SS
    if diag % 2 != 0:
        diag += 1
    local_sz = diag * SS
    lcx = local_sz / 2.0
    lcy = local_sz / 2.0

    strip_local = Image.new("RGBA", (local_sz, local_sz), (0, 0, 0, 0))
    ds = ImageDraw.Draw(strip_local)

    mask_entries: List[Tuple[int, Image.Image, Dict[str, Any]]] = []
    rad = math.radians(angle_deg)
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)

    slot_index = 1
    for st in strips:
        dy_from_stack = st["cy"] - stack_cy
        sc_y = lcy + dy_from_stack * SS

        # Ribbon body
        rx0 = int(round(lcx - (RIBBON_W / 2.0) * SS))
        rx1 = int(round(lcx + (RIBBON_W / 2.0) * SS)) - 1
        ry0 = int(round(sc_y - (strip_h / 2.0) * SS))
        ry1 = int(round(sc_y + (strip_h / 2.0) * SS)) - 1
        ds.rectangle((rx0, ry0, rx1, ry1), fill=INK_RGBA)

        # Sprocket holes punched cleanly to alpha = 0 along top and bottom rails
        top_sp_cy = sc_y - (strip_h / 2.0 - rail_h / 2.0) * SS
        bot_sp_cy = sc_y + (strip_h / 2.0 - rail_h / 2.0) * SS
        num_sp = int(RIBBON_W // sprocket_pitch) + 2
        half_n = num_sp // 2
        for k in range(-half_n, half_n + 1):
            sp_cx = lcx + k * sprocket_pitch * SS
            sx0 = sp_cx - (sprocket_w / 2.0) * SS
            sx1 = sp_cx + (sprocket_w / 2.0) * SS
            if sx1 < rx0 + 2 * SS or sx0 > rx1 - 2 * SS:
                continue
            for sp_cy in (top_sp_cy, bot_sp_cy):
                sy0 = sp_cy - (sprocket_h / 2.0) * SS
                sy1 = sp_cy + (sprocket_h / 2.0) * SS
                ds.rounded_rectangle(
                    (sx0, sy0, sx1, sy1),
                    radius=sprocket_r * SS,
                    fill=(0, 0, 0, 0),
                )

        # Inner photo windows
        total_slots_w = slots_per_strip * slot_w + (slots_per_strip - 1) * slot_gap
        start_x_offset = -total_slots_w / 2.0 + slot_w / 2.0
        for col in range(slots_per_strip):
            dx_from_stack = start_x_offset + col * (slot_w + slot_gap)
            win_cx = lcx + dx_from_stack * SS
            win_cy = sc_y

            wx0 = win_cx - (slot_w / 2.0) * SS
            wx1 = win_cx + (slot_w / 2.0) * SS
            wy0 = win_cy - (photo_h / 2.0) * SS
            wy1 = win_cy + (photo_h / 2.0) * SS

            # Punch transparent window out of filmstrip ribbon
            ds.rounded_rectangle(
                (wx0, wy0, wx1, wy1),
                radius=slot_r * SS,
                fill=(0, 0, 0, 0),
            )

            # Build matching clipping mask (+MASK_PAD px on every edge for zero-seam overlap)
            m_local = Image.new("RGBA", (local_sz, local_sz), (0, 0, 0, 0))
            dm = ImageDraw.Draw(m_local)
            pad_ss = MASK_PAD * SS
            dm.rounded_rectangle(
                (wx0 - pad_ss, wy0 - pad_ss, wx1 + pad_ss, wy1 + pad_ss),
                radius=(slot_r + 1.0) * SS,
                fill=MASK_FILL,
            )
            full_mask = _clip_to_front(_rotate_and_paste(m_local, angle_deg, CENTER_X, stack_cy))
            bbox = full_mask.getbbox() or (0, 0, CANVAS_W, FRONT_H)

            # Analytical rotated slot center in CW-positive Photoshop coordinates:
            # x' = x*cos(a) - y*sin(a), y' = x*sin(a) + y*cos(a)
            rot_cx = CENTER_X + (dx_from_stack * cos_a - dy_from_stack * sin_a)
            rot_cy = stack_cy + (dx_from_stack * sin_a + dy_from_stack * cos_a)
            bbox_cx = (bbox[0] + bbox[2]) / 2.0
            bbox_cy = (bbox[1] + bbox[3]) / 2.0
            err_x = abs(rot_cx - bbox_cx)
            err_y = abs(rot_cy - bbox_cy)
            if err_x > 1.5 or err_y > 1.5:
                raise RuntimeError(
                    f"Slot center mismatch in {cfg['name']} slot {slot_index}: "
                    f"analytic=({rot_cx:.2f},{rot_cy:.2f}) vs bbox=({bbox_cx:.2f},{bbox_cy:.2f})"
                )

            slot_meta = {
                "n": slot_index,
                "mask_file": f"mask_{cfg['name']}_{slot_index}.png",
                "bbox": list(bbox),
                "cx": round(rot_cx, 2),
                "cy": round(rot_cy, 2),
                "unrot_w": slot_w + 2 * MASK_PAD,
                "unrot_h": photo_h + 2 * MASK_PAD,
                "angle_deg": angle_deg,
            }
            mask_entries.append((slot_index, full_mask, slot_meta))
            slot_index += 1

    full_strip = _clip_to_front(_rotate_and_paste(strip_local, angle_deg, CENTER_X, stack_cy))
    return full_strip, mask_entries


def _build_back_sprocket_ticks() -> Image.Image:
    """Create crisp minimalist top & bottom horizontal rows of 34 square sprocket ticks
    on the Back card (strictly inside Printway cyan safe zone x=43..978, y=687..1244).
    """
    w_ss, h_ss = CANVAS_W * SS, CANVAS_H * SS
    im = Image.new("RGBA", (w_ss, h_ss), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)

    count = 34
    tick_w = 12.0
    tick_h = 10.0
    tick_r = 2.0
    pitch = 26.0
    half_span = (count - 1) * pitch / 2.0
    start_x = CENTER_X - half_span

    for row_cy in (708.0, 1226.0):
        for i in range(count):
            cx = start_x + i * pitch
            x0 = (cx - tick_w / 2.0) * SS
            x1 = (cx + tick_w / 2.0) * SS
            y0 = (row_cy - tick_h / 2.0) * SS
            y1 = (row_cy + tick_h / 2.0) * SS
            draw.rounded_rectangle((x0, y0, x1, y1), radius=tick_r * SS, fill=INK_RGBA)

    out = im.resize((CANVAS_W, CANVAS_H), Image.LANCZOS)
    return _clip_to_back(out)


def _build_minimal_heart(color_rgba: Tuple[int, int, int, int], size: int = 128) -> Image.Image:
    """Create a whisper-thin, crisp outline heart (matches prepare_polaroid_assets.py)."""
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


def main() -> None:
    base_dir = Path(__file__).resolve().parent
    out_dir = base_dir / "assets" / "filmstrip_r01"
    out_dir.mkdir(parents=True, exist_ok=True)

    layout_configs: List[Dict[str, Any]] = [
        {
            "name": "1_Photo",
            "angle_deg": -2.5,
            "strips": [{"cy": 326.0}],
            "strip_h": 362,
            "rail_h": 36,
            "photo_h": 290,
            "sprocket_w": 16,
            "sprocket_h": 14,
            "sprocket_r": 2.5,
            "sprocket_pitch": 34,
            "slots_per_strip": 1,
            "slot_w": 876,
            "slot_gap": 0,
            "slot_r": 3.0,
        },
        {
            "name": "2_Photos",
            "angle_deg": -2.5,
            "strips": [{"cy": 326.0}],
            "strip_h": 362,
            "rail_h": 36,
            "photo_h": 290,
            "sprocket_w": 16,
            "sprocket_h": 14,
            "sprocket_r": 2.5,
            "sprocket_pitch": 34,
            "slots_per_strip": 2,
            "slot_w": 434,
            "slot_gap": 20,
            "slot_r": 3.0,
        },
        {
            "name": "4_Photos",
            "angle_deg": -1.6,
            "strips": [{"cy": 220.0}, {"cy": 432.0}],
            "strip_h": 200,
            "rail_h": 21,
            "photo_h": 158,
            "sprocket_w": 11,
            "sprocket_h": 9,
            "sprocket_r": 1.8,
            "sprocket_pitch": 24,
            "slots_per_strip": 2,
            "slot_w": 408,
            "slot_gap": 20,
            "slot_r": 2.5,
        },
        {
            "name": "6_Photos",
            "angle_deg": -1.5,
            "strips": [{"cy": 220.0}, {"cy": 432.0}],
            "strip_h": 200,
            "rail_h": 21,
            "photo_h": 158,
            "sprocket_w": 11,
            "sprocket_h": 9,
            "sprocket_r": 1.8,
            "sprocket_pitch": 24,
            "slots_per_strip": 3,
            "slot_w": 288,
            "slot_gap": 14,
            "slot_r": 2.5,
        },
    ]

    spec: Dict[str, Any] = {
        "canvas": [CANVAS_W, CANVAS_H],
        "dpi": 300,
        "ink_hex": "#14171C",
        "layouts": {},
    }

    for cfg in layout_configs:
        name = cfg["name"]
        strip_img, mask_entries = _build_layout_assets(cfg)
        strip_file = f"strip_{name}.png"
        strip_img.save(out_dir / strip_file, "PNG", optimize=True)

        sb = strip_img.getbbox()
        slots_meta: List[Dict[str, Any]] = []
        for idx, mask_img, meta in mask_entries:
            mask_img.save(out_dir / meta["mask_file"], "PNG", optimize=True)
            slots_meta.append(meta)

        spec["layouts"][name] = {
            "strip_file": strip_file,
            "strip_bbox": list(sb) if sb else None,
            "angle_deg": cfg["angle_deg"],
            "slots": slots_meta,
        }
        print(f"[OK] {name}: strip={strip_file} bbox={sb}, slots={len(slots_meta)}")

    back_ticks = _build_back_sprocket_ticks()
    back_ticks.save(out_dir / "back_sprocket_ticks.png", "PNG", optimize=True)
    print(f"[OK] back_sprocket_ticks.png bbox={back_ticks.getbbox()}")

    heart = _build_minimal_heart(INK_RGBA, 128)
    heart.save(out_dir / "heart_thin_dark.png", "PNG", optimize=True)
    print(f"[OK] heart_thin_dark.png size={heart.size}")

    spec_path = out_dir / "filmstrip_r01_spec.json"
    spec_path.write_text(json.dumps(spec, indent=2), encoding="utf-8")
    print(f"[OK] Saved spec: {spec_path}")


if __name__ == "__main__":
    main()
