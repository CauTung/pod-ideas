"""Prepare 3 distinct Vintage Creative Frame asset packs for the Printway
3.35" x 2.1" 2-sided Metal Wallet Insert Card (1022 x 1288 px @ 300 DPI).

Styles generated into assets/vintage/:
  - v1_heirloom : Victorian Engraved Filigree & Cabinet-Card Notched Frame
  - v2_filmstrip: Retro 35mm Analog Cinema Filmstrip & Contact Sheet
  - v3_postage  : Vintage Scalloped Postage Stamp & Keepsake Postcard

Every mask and overlay PNG is tight-cropped to its exact non-transparent bbox
(x0, y0, x1, y1), and written to both:
  - assets/vintage/vintage_spec.json
  - assets/vintage/vintage_manifest.jsxinc  (pure ES3 include for Photoshop JSX)
"""

from __future__ import annotations

import json
import math
import os
import shutil
from typing import Dict, List, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VINTAGE_DIR = os.path.join(BASE_DIR, "assets", "vintage")
RAW_DIR = os.path.join(VINTAGE_DIR, "raw")

CANVAS_W = 1022
CANVAS_H = 1288
DPI = 300
SS = 4  # 4x supersampling for silky 300 DPI curves & scalloped teeth

# Default artifact sources (copied into assets/vintage/raw/ for portability)
RAW_SOURCES = {
    "corner_filigree": (
        r"C:\Users\ADMIN\.gemini\antigravity\brain\e9f45b3b-a5ca-4897-8dc0-5a9e0b92c003"
        r"\vintage_corner_filigree_top_left_1797913916787.jpg"
    ),
    "divider_flourish": (
        r"C:\Users\ADMIN\.gemini\antigravity\brain\e9f45b3b-a5ca-4897-8dc0-5a9e0b92c003"
        r"\victorian_scrollwork_divider_engraving_1797913915087.jpg"
    ),
    "laurel_heart": (
        r"C:\Users\ADMIN\.gemini\antigravity\brain\e9f45b3b-a5ca-4897-8dc0-5a9e0b92c003"
        r"\vintage_engraved_heart_laurel_emblem_v3_1797913955021.jpg"
    ),
}

COURIER_BOLD = r"C:\Windows\Fonts\courbd.ttf"


# ---------------------------------------------------------------------------
# Helpers: Ornament extraction, tight cropping & geometry primitives
# ---------------------------------------------------------------------------

def ensure_raw_ornaments() -> Dict[str, str]:
    os.makedirs(RAW_DIR, exist_ok=True)
    out = {}
    for key, src in RAW_SOURCES.items():
        dst = os.path.join(RAW_DIR, f"{key}.jpg")
        if not os.path.exists(dst) and os.path.exists(src):
            shutil.copy2(src, dst)
        if not os.path.exists(dst):
            raise FileNotFoundError(f"Missing ornament source for {key}: {dst}")
        out[key] = dst
    return out


def extract_white_engraving_rgba(src_path: str, out_path: str, is_corner_tl: bool = False) -> Image.Image:
    """Convert pure white-on-black engraving JPG to crisp pure-white RGBA."""
    im = Image.open(src_path).convert("L")
    lum = np.array(im, dtype=np.float32)

    # Smooth alpha ramp eliminating JPEG black noise while keeping edges crisp
    alpha = np.clip((lum - 38.0) / (185.0 - 38.0), 0.0, 1.0)
    alpha_u8 = (alpha * 255.0).round().astype(np.uint8)

    # Remove tiny isolated compression specks (< 25 px) via connected components
    binary = (alpha_u8 > 20).astype(np.uint8)
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(binary, connectivity=8)
    keep = np.zeros_like(binary)
    for lbl in range(1, num_labels):
        if stats[lbl, cv2.CC_STAT_AREA] >= 25:
            keep[labels == lbl] = 1
    alpha_u8 = alpha_u8 * keep

    # Trim transparent margins
    ys, xs = np.where(alpha_u8 > 8)
    pad = 2
    x0 = max(0, int(xs.min()) - pad)
    y0 = max(0, int(ys.min()) - pad)
    x1 = min(alpha_u8.shape[1], int(xs.max()) + 1 + pad)
    y1 = min(alpha_u8.shape[0], int(ys.max()) + 1 + pad)
    alpha_crop = alpha_u8[y0:y1, x0:x1]

    # Auto-orient corner filigree so the dense L-elbow sits firmly at Top-Left
    if is_corner_tl:
        ch, cw = alpha_crop.shape
        mh, mw = ch // 2, cw // 2
        q_tl = int((alpha_crop[:mh, :mw] > 128).sum())
        q_tr = int((alpha_crop[:mh, mw:] > 128).sum())
        q_bl = int((alpha_crop[mh:, :mw] > 128).sum())
        q_br = int((alpha_crop[mh:, mw:] > 128).sum())
        best = max([("TL", q_tl), ("TR", q_tr), ("BL", q_bl), ("BR", q_br)], key=lambda kv: kv[1])[0]
        if best in ("TR", "BR"):
            alpha_crop = np.fliplr(alpha_crop)
        if best in ("BL", "BR"):
            alpha_crop = np.flipud(alpha_crop)

    rgba = np.zeros((alpha_crop.shape[0], alpha_crop.shape[1], 4), dtype=np.uint8)
    rgba[:, :, 0] = 255
    rgba[:, :, 1] = 255
    rgba[:, :, 2] = 255
    rgba[:, :, 3] = alpha_crop

    out_im = Image.fromarray(rgba, mode="RGBA")
    out_im.save(out_path, "PNG")
    print(f"Ornament saved: {os.path.basename(out_path)} size={out_im.size}")
    return out_im


def new_ss_canvas(w: int = CANVAS_W, h: int = CANVAS_H) -> Image.Image:
    return Image.new("L", (w * SS, h * SS), 0)


def downsample_white_rgba(mask_ss: Image.Image) -> Image.Image:
    """Downsample supersampled grayscale mask to pure-white RGBA canvas."""
    a = mask_ss.resize((CANVAS_W, CANVAS_H), Image.LANCZOS)
    arr = np.array(a, dtype=np.uint8)
    rgba = np.zeros((CANVAS_H, CANVAS_W, 4), dtype=np.uint8)
    rgba[:, :, 0] = 255
    rgba[:, :, 1] = 255
    rgba[:, :, 2] = 255
    rgba[:, :, 3] = arr
    return Image.fromarray(rgba, mode="RGBA")


def save_tight_crop(rgba: Image.Image, filename: str) -> Dict[str, object]:
    """Crop full-canvas RGBA to tight non-transparent bbox and save PNG."""
    arr = np.array(rgba)
    ys, xs = np.where(arr[:, :, 3] > 2)
    if len(xs) == 0:
        raise ValueError(f"Empty image for {filename}")
    x0 = max(0, int(xs.min()))
    y0 = max(0, int(ys.min()))
    x1 = min(rgba.width, int(xs.max()) + 1)
    y1 = min(rgba.height, int(ys.max()) + 1)
    crop = rgba.crop((x0, y0, x1, y1))
    full_path = os.path.join(VINTAGE_DIR, filename)
    crop.save(full_path, "PNG")
    return {
        "file": filename,
        "x0": x0,
        "y0": y0,
        "x1": x1,
        "y1": y1,
        "w": x1 - x0,
        "h": y1 - y0,
    }


def composite_alpha_max(base_rgba: Image.Image, overlay_rgba: Image.Image, dest_xy: Tuple[int, int]) -> None:
    """Composite a pure-white RGBA ornament onto a pure-white RGBA canvas cleanly."""
    ox, oy = dest_xy
    ow, oh = overlay_rgba.size
    b_arr = np.array(base_rgba, dtype=np.uint8)
    o_arr = np.array(overlay_rgba, dtype=np.uint8)

    x0 = max(0, ox)
    y0 = max(0, oy)
    x1 = min(base_rgba.width, ox + ow)
    y1 = min(base_rgba.height, oy + oh)
    if x1 <= x0 or y1 <= y0:
        return
    sx0, sy0 = x0 - ox, y0 - oy
    sx1, sy1 = sx0 + (x1 - x0), sy0 + (y1 - y0)

    b_arr[y0:y1, x0:x1, 0:3] = 255
    b_arr[y0:y1, x0:x1, 3] = np.maximum(b_arr[y0:y1, x0:x1, 3], o_arr[sy0:sy1, sx0:sx1, 3])
    base_rgba.paste(Image.fromarray(b_arr, mode="RGBA"))


def notched_rect_mask(x0: float, y0: float, x1: float, y1: float, r: float, steps: int = 24) -> List[Tuple[float, float]]:
    """Polygon points for a Victorian concave-notched-corner rectangle (clockwise, in SS coords)."""
    pts: List[Tuple[float, float]] = []
    corners = [
        (x0, y0, 90.0, 0.0),       # TL notch: (x0, y0+r) -> inward curve -> (x0+r, y0)
        (x1, y0, 180.0, 90.0),     # TR notch: (x1-r, y0) -> inward curve -> (x1, y0+r)
        (x1, y1, 270.0, 180.0),    # BR notch: (x1, y1-r) -> inward curve -> (x1-r, y1)
        (x0, y1, 360.0, 270.0),    # BL notch: (x0+r, y1) -> inward curve -> (x0, y1-r)
    ]
    for cx, cy, a_start, a_end in corners:
        for i in range(steps + 1):
            ang = math.radians(a_start + (a_end - a_start) * (i / steps))
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def beveled_rect_pts(x0: float, y0: float, x1: float, y1: float, bevel: float) -> List[Tuple[float, float]]:
    return [
        (x0 + bevel, y0), (x1 - bevel, y0),
        (x1, y0 + bevel), (x1, y1 - bevel),
        (x1 - bevel, y1), (x0 + bevel, y1),
        (x0, y1 - bevel), (x0, y0 + bevel),
    ]


def draw_diamond(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, fill: int = 255) -> None:
    draw.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=fill)


def draw_four_corners(
    frame_rgba: Image.Image,
    corner_tl: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    size_px: int,
    clear_margin: int = 0,
) -> None:
    """Optionally clear straight border lines behind corner filigree, then stamp all 4."""
    cw = size_px
    ch = int(round(size_px * (corner_tl.height / corner_tl.width)))
    tl = corner_tl.resize((cw, ch), Image.LANCZOS)
    tr = tl.transpose(Image.FLIP_LEFT_RIGHT)
    bl = tl.transpose(Image.FLIP_TOP_BOTTOM)
    br = tl.transpose(Image.ROTATE_180)

    if clear_margin > 0:
        arr = np.array(frame_rgba, dtype=np.uint8)
        m = clear_margin
        arr[max(0, y0 - 6) : y0 + m, max(0, x0 - 6) : x0 + m, 3] = 0
        arr[max(0, y0 - 6) : y0 + m, max(0, x1 - m) : x1 + 6, 3] = 0
        arr[max(0, y1 - m) : y1 + 6, max(0, x0 - 6) : x0 + m, 3] = 0
        arr[max(0, y1 - m) : y1 + 6, max(0, x1 - m) : x1 + 6, 3] = 0
        frame_rgba.paste(Image.fromarray(arr, mode="RGBA"))

    composite_alpha_max(frame_rgba, tl, (x0, y0))
    composite_alpha_max(frame_rgba, tr, (x1 - cw, y0))
    composite_alpha_max(frame_rgba, bl, (x0, y1 - ch))
    composite_alpha_max(frame_rgba, br, (x1 - cw, y1 - ch))


def paste_divider_centered(
    frame_rgba: Image.Image,
    divider: Image.Image,
    cx: int,
    cy: int,
    target_w: int,
) -> Tuple[int, int]:
    """Place scrollwork divider centered at (cx, cy); return (left_x, right_x)."""
    tw = target_w
    th = max(1, int(round(tw * (divider.height / divider.width))))
    d_rs = divider.resize((tw, th), Image.LANCZOS)
    lx = cx - tw // 2
    ty = cy - th // 2
    composite_alpha_max(frame_rgba, d_rs, (lx, ty))
    return lx, lx + tw


def draw_notched_double_border(
    draw: ImageDraw.ImageDraw,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    notch_r: float,
    outer_w: float = 2.6,
    inner_gap: float = 6.0,
    inner_w: float = 1.4,
    dot_r: float = 3.0,
) -> None:
    """Draw a Victorian concave-notched double border + tiny corner accent dots."""
    pts_out = notched_rect_mask(x0 * SS, y0 * SS, x1 * SS, y1 * SS, notch_r * SS)
    draw.line(pts_out + [pts_out[0]], fill=255, width=max(1, int(round(outer_w * SS))), joint="curve")

    pts_in = notched_rect_mask(
        (x0 + inner_gap) * SS,
        (y0 + inner_gap) * SS,
        (x1 - inner_gap) * SS,
        (y1 - inner_gap) * SS,
        max(4.0, notch_r - inner_gap * 0.55) * SS,
    )
    draw.line(pts_in + [pts_in[0]], fill=255, width=max(1, int(round(inner_w * SS))), joint="curve")

    # Delicate corner dots nested outside each concave curve
    offset = notch_r * 0.42
    for (dx, dy) in (
        (x0 + offset, y0 + offset),
        (x1 - offset, y0 + offset),
        (x1 - offset, y1 - offset),
        (x0 + offset, y1 - offset),
    ):
        draw_diamond(draw, dx * SS, dy * SS, dot_r * SS, fill=255)


def make_notched_photo_mask_rgba(x0: float, y0: float, x1: float, y1: float, notch_r: float) -> Image.Image:
    ms = new_ss_canvas()
    d = ImageDraw.Draw(ms)
    pts = notched_rect_mask(x0 * SS, y0 * SS, x1 * SS, y1 * SS, notch_r * SS)
    d.polygon(pts, fill=255)
    return downsample_white_rgba(ms)


def make_rounded_photo_mask_rgba(x0: float, y0: float, x1: float, y1: float, radius: float) -> Image.Image:
    ms = new_ss_canvas()
    d = ImageDraw.Draw(ms)
    d.rounded_rectangle((x0 * SS, y0 * SS, x1 * SS, y1 * SS), radius=radius * SS, fill=255)
    return downsample_white_rgba(ms)


def make_rect_photo_mask_rgba(x0: float, y0: float, x1: float, y1: float) -> Image.Image:
    ms = new_ss_canvas()
    d = ImageDraw.Draw(ms)
    d.rectangle((x0 * SS, y0 * SS, x1 * SS, y1 * SS), fill=255)
    return downsample_white_rgba(ms)


def draw_scalloped_stamp_border(
    mask_ss: Image.Image,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    pitch: float = 16.0,
    scallop_r: float = 4.6,
    outer_stroke: float = 2.6,
    inner_inset: float = 12.0,
    inner_stroke: float = 1.6,
) -> None:
    """Draw a laser-crisp scalloped postage-stamp perforated border on SS mask."""
    # Step 1: build filled stamp silhouette minus circular edge perforations
    tmp = Image.new("L", mask_ss.size, 0)
    td = ImageDraw.Draw(tmp)
    sx0, sy0, sx1, sy1 = x0 * SS, y0 * SS, x1 * SS, y1 * SS
    td.rectangle((sx0, sy0, sx1, sy1), fill=255)

    w = x1 - x0
    h = y1 - y0
    nx = max(4, int(round(w / pitch)))
    ny = max(4, int(round(h / pitch)))
    dx = w / nx
    dy = h / ny
    sr = scallop_r * SS

    # Punch semicircular perforations along all 4 edges (centered at edge mid-intervals)
    for i in range(nx):
        cx = (x0 + (i + 0.5) * dx) * SS
        td.ellipse((cx - sr, sy0 - sr, cx + sr, sy0 + sr), fill=0)
        td.ellipse((cx - sr, sy1 - sr, cx + sr, sy1 + sr), fill=0)
    for j in range(ny):
        cy = (y0 + (j + 0.5) * dy) * SS
        td.ellipse((sx0 - sr, cy - sr, sx0 + sr, cy + sr), fill=0)
        td.ellipse((sx1 - sr, cy - sr, sx1 + sr, cy + sr), fill=0)

    # Also subtly clip the 4 outer corners symmetrically
    cr = scallop_r * 0.72 * SS
    for (kx, ky) in ((sx0, sy0), (sx1, sy0), (sx1, sy1), (sx0, sy1)):
        td.ellipse((kx - cr, ky - cr, kx + cr, ky + cr), fill=0)

    # Step 2: compute crisp contour outline via morphological erosion (guaranteed uniform stroke!)
    arr = np.array(tmp, dtype=np.uint8)
    k_px = max(3, int(round(outer_stroke * SS)))
    if k_px % 2 == 0:
        k_px += 1
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k_px, k_px))
    eroded = cv2.erode(arr, kernel)
    outline = cv2.subtract(arr, eroded)

    # Composite outline into master SS mask
    m_arr = np.array(mask_ss, dtype=np.uint8)
    m_arr = np.maximum(m_arr, outline)
    mask_ss.paste(Image.fromarray(m_arr, mode="L"))

    # Step 3: crisp inner rectangular hairline framing the photo aperture
    d = ImageDraw.Draw(mask_ss)
    ix0 = (x0 + inner_inset) * SS
    iy0 = (y0 + inner_inset) * SS
    ix1 = (x1 - inner_inset) * SS
    iy1 = (y1 - inner_inset) * SS
    d.rectangle((ix0, iy0, ix1, iy1), outline=255, width=max(1, int(round(inner_stroke * SS))))


def draw_dashed_line(
    draw: ImageDraw.ImageDraw,
    x0: float,
    x1: float,
    y: float,
    dash: float = 10.0,
    gap: float = 8.0,
    width: float = 2.0,
) -> None:
    cur = x0
    w_px = max(1, int(round(width * SS)))
    while cur < x1:
        end = min(x1, cur + dash)
        draw.line([(cur * SS, y * SS), (end * SS, y * SS)], fill=255, width=w_px)
        cur += dash + gap


def draw_dotted_line(
    draw: ImageDraw.ImageDraw,
    x0: float,
    x1: float,
    y: float,
    spacing: float = 12.0,
    r: float = 1.7,
) -> None:
    cur = x0
    while cur <= x1:
        draw.ellipse(((cur - r) * SS, (y - r) * SS, (cur + r) * SS, (y + r) * SS), fill=255)
        cur += spacing


def draw_sprocket_row(
    draw: ImageDraw.ImageDraw,
    x0: float,
    x1: float,
    y_center: float,
    sw: float = 20.0,
    sh: float = 14.0,
    step: float = 36.0,
    radius: float = 3.0,
    stroke: float = 2.0,
) -> None:
    """Draw a row of crisp outlined 35mm film sprocket perforations."""
    total_span = x1 - x0
    count = int((total_span - sw) // step) + 1
    actual_w = (count - 1) * step + sw
    start_x = x0 + (total_span - actual_w) / 2.0
    for i in range(count):
        sx = start_x + i * step
        draw.rounded_rectangle(
            (sx * SS, (y_center - sh / 2.0) * SS, (sx + sw) * SS, (y_center + sh / 2.0) * SS),
            radius=radius * SS,
            outline=255,
            width=max(1, int(round(stroke * SS))),
        )


def draw_arrow_triangle_up(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float = 4.2) -> None:
    draw.polygon(
        [
            (cx * SS, (cy - size) * SS),
            ((cx + size * 0.9) * SS, (cy + size * 0.65) * SS),
            ((cx - size * 0.9) * SS, (cy + size * 0.65) * SS),
        ],
        fill=255,
    )


def get_mono_font(pt_px: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(COURIER_BOLD, pt_px * SS)
    except Exception:
        return ImageFont.load_default()


# ---------------------------------------------------------------------------
# Style 1: v1_heirloom — Victorian Engraved Filigree & Cabinet-Card Notched
# ---------------------------------------------------------------------------

def build_v1_heirloom(corner_tl: Image.Image, divider: Image.Image) -> Dict[str, object]:
    prefix = "v1_heirloom"
    layouts: Dict[str, object] = {}

    def make_front_base() -> Image.Image:
        ms = new_ss_canvas()
        d = ImageDraw.Draw(ms)
        # Outer Victorian double engraved frame (fits cleanly inside Printway safe zone)
        ox0, oy0, ox1, oy1 = 38, 34, 984, 608
        d.rectangle((ox0 * SS, oy0 * SS, ox1 * SS, oy1 * SS), outline=255, width=int(2.8 * SS))
        d.rectangle(((ox0 + 6) * SS, (oy0 + 6) * SS, (ox1 - 6) * SS, (oy1 - 6) * SS), outline=255, width=int(1.4 * SS))

        # Horizontal divider hairlines flanking central scrollwork flourish at y=466
        d.line([(68 * SS, 466 * SS), (336 * SS, 466 * SS)], fill=255, width=int(1.6 * SS))
        d.line([(686 * SS, 466 * SS), (954 * SS, 466 * SS)], fill=255, width=int(1.6 * SS))
        draw_diamond(d, 68 * SS, 466 * SS, 3.8 * SS)
        draw_diamond(d, 954 * SS, 466 * SS, 3.8 * SS)
        draw_diamond(d, 336 * SS, 466 * SS, 2.8 * SS)
        draw_diamond(d, 686 * SS, 466 * SS, 2.8 * SS)

        rgba = downsample_white_rgba(ms)
        # Stamp 4 symmetrical engraved Victorian corner filigrees (clear straight lines behind them)
        draw_four_corners(rgba, corner_tl, ox0 - 2, oy0 - 2, ox1 + 2, oy1 + 2, size_px=108, clear_margin=24)
        # Center scrollwork divider flourish
        paste_divider_centered(rgba, divider, CANVAS_W // 2, 466, target_w=340)
        return rgba

    # Define photo slot geometries inside x=114..908, y=72..434 (clear of corner filigree!)
    slot_defs = {
        "1_Photo": ([(120, 72, 902, 434)], 28.0, 2.8, 1.4, 3.4),
        "2_Photos": (
            [(110, 74, 496, 432), (526, 74, 912, 432)],
            22.0, 2.4, 1.3, 2.8,
        ),
        "4_Photos": (
            [
                (114, 70, 498, 240), (524, 70, 908, 240),
                (114, 260, 498, 430), (524, 260, 908, 430),
            ],
            16.0, 2.2, 1.2, 2.4,
        ),
        "6_Photos": (
            [
                (110, 70, 366, 240), (382, 70, 640, 240), (656, 70, 912, 240),
                (110, 260, 366, 430), (382, 260, 640, 430), (656, 260, 912, 430),
            ],
            13.0, 2.0, 1.1, 2.1,
        ),
    }

    for layout_name, (boxes, nr, ow, iw, dr) in slot_defs.items():
        frame_rgba = make_front_base()
        # Draw inner double notched contour borders around each photo slot
        border_ms = new_ss_canvas()
        bd = ImageDraw.Draw(border_ms)
        masks_meta = []
        for idx, (x0, y0, x1, y1) in enumerate(boxes, start=1):
            # Photo aperture inset by 12px inside outer engraved border so metal breathes cleanly
            inset = 11.0 if len(boxes) <= 2 else 9.0
            draw_notched_double_border(bd, x0, y0, x1, y1, nr, outer_w=ow, inner_gap=5.5, inner_w=iw, dot_r=dr)
            mask_rgba = make_notched_photo_mask_rgba(
                x0 + inset, y0 + inset, x1 - inset, y1 - inset, max(6.0, nr - inset * 0.52)
            )
            m_meta = save_tight_crop(mask_rgba, f"{prefix}_mask_{layout_name}_{idx}.png")
            masks_meta.append(m_meta)

        # Tiny decorative center diamond accent between paired/grid frames
        if layout_name == "2_Photos":
            draw_diamond(bd, 511 * SS, 252 * SS, 5.5 * SS)
            bd.line([(511 * SS, 108 * SS), (511 * SS, 236 * SS)], fill=255, width=int(1.2 * SS))
            bd.line([(511 * SS, 268 * SS), (511 * SS, 396 * SS)], fill=255, width=int(1.2 * SS))
        elif layout_name == "4_Photos":
            draw_diamond(bd, 511 * SS, 250 * SS, 5.5 * SS)

        composite_alpha_max(frame_rgba, downsample_white_rgba(border_ms), (0, 0))
        overlay_meta = save_tight_crop(frame_rgba, f"{prefix}_frame_front_{layout_name}.png")
        layouts[layout_name] = {"frame": overlay_meta, "masks": masks_meta}

    # Back frame: matching double engraved hairline + 4 mirrored AI corner filigrees + divider below title
    bms = new_ss_canvas()
    bd = ImageDraw.Draw(bms)
    bx0, by0, bx1, by1 = 38, 678, 984, 1252
    bd.rectangle((bx0 * SS, by0 * SS, bx1 * SS, by1 * SS), outline=255, width=int(2.8 * SS))
    bd.rectangle(((bx0 + 6) * SS, (by0 + 6) * SS, (bx1 - 6) * SS, (by1 - 6) * SS), outline=255, width=int(1.4 * SS))
    # Subtle side ticks flanking the title divider
    bd.line([(250 * SS, 822 * SS), (390 * SS, 822 * SS)], fill=255, width=int(1.3 * SS))
    bd.line([(632 * SS, 822 * SS), (772 * SS, 822 * SS)], fill=255, width=int(1.3 * SS))
    draw_diamond(bd, 250 * SS, 822 * SS, 3.0 * SS)
    draw_diamond(bd, 772 * SS, 822 * SS, 3.0 * SS)

    back_rgba = downsample_white_rgba(bms)
    draw_four_corners(back_rgba, corner_tl, bx0 - 2, by0 - 2, bx1 + 2, by1 + 2, size_px=108, clear_margin=24)
    paste_divider_centered(back_rgba, divider, CANVAS_W // 2, 822, target_w=248)
    back_meta = save_tight_crop(back_rgba, f"{prefix}_frame_back.png")

    return {
        "id": prefix,
        "display_name": "V1: Heirloom Filigree (Victorian Engraved)",
        "psd_name": "WalletCard_Vintage_V1_Heirloom_NoBG.psd",
        "title_fonts": ["PalatinoLinotype-Bold", "Garamond-Bold", "BookmanOldStyle-Bold", "Georgia-Bold"],
        "italic_fonts": ["PalatinoLinotype-Italic", "Garamond-Italic", "Georgia-Italic", "TimesNewRomanPS-ItalicMT"],
        "sans_fonts": ["Georgia", "PalatinoLinotype-Roman", "TimesNewRomanPSMT"],
        "back_icon": "orn_laurel_heart.png",
        "back_icon_size": [108, 56],
        "back_icon_cy": 1096,
        "front_title_pos": [126, 558, 66, 130],      # [x, y, sizePx, tracking]
        "front_love_pos": [894, 514, 29, 15],
        "front_names_pos": [894, 556, 28, 12],
        "back_title_pos": [511, 782, 48, 220],
        "back_msg_pos": [511, 862, 34, 148],        # [cx, topY, sizePx, autoLeading%]
        "back_names_pos": [511, 1172, 29, 30],
        "frame_back": back_meta,
        "layouts": layouts,
    }


# ---------------------------------------------------------------------------
# Style 2: v2_filmstrip — Retro 35mm Analog Cinema Filmstrip & Contact Sheet
# ---------------------------------------------------------------------------

def build_v2_filmstrip() -> Dict[str, object]:
    prefix = "v2_filmstrip"
    layouts: Dict[str, object] = {}
    font_sm = get_mono_font(12)
    font_xs = get_mono_font(11)

    def draw_front_bottom_retro_brackets(d: ImageDraw.ImageDraw) -> None:
        # Clean L-corner vintage cinema brackets framing bottom text strip (y=486..604)
        w_line = int(2.6 * SS)
        # Bottom-left bracket
        d.line([(42 * SS, 574 * SS), (42 * SS, 604 * SS), (82 * SS, 604 * SS)], fill=255, width=w_line)
        # Bottom-right bracket
        d.line([(980 * SS, 574 * SS), (980 * SS, 604 * SS), (940 * SS, 604 * SS)], fill=255, width=w_line)
        # Subtle vintage horizontal rule beneath filmstrip
        d.line([(106 * SS, 604 * SS), (916 * SS, 604 * SS)], fill=255, width=int(1.2 * SS))
        draw_diamond(d, 511 * SS, 604 * SS, 3.2 * SS)
        # Clean caption with geometric dots (no tofu fallback)
        d.text((511 * SS, 482 * SS), "35MM  -  MEMORY 400  -  ARCHIVE PRINT", fill=255, font=font_sm, anchor="mm")
        d.ellipse(((320 - 3) * SS, (482 - 3) * SS, (320 + 3) * SS, (482 + 3) * SS), fill=255)
        d.ellipse(((702 - 3) * SS, (482 - 3) * SS, (702 + 3) * SS, (482 + 3) * SS), fill=255)

    slot_defs = {
        "1_Photo": (
            [(64, 96, 958, 418)],
            True,
            False,
        ),
        "2_Photos": (
            [(64, 96, 496, 418), (526, 96, 958, 418)],
            False,
            False,
        ),
        "4_Photos": (
            [
                (64, 88, 496, 234), (526, 88, 958, 234),
                (64, 286, 496, 430), (526, 286, 958, 430),
            ],
            False,
            True,
        ),
        "6_Photos": (
            [
                (64, 88, 342, 234), (372, 88, 650, 234), (680, 88, 958, 234),
                (64, 286, 342, 430), (372, 286, 650, 430), (680, 286, 958, 430),
            ],
            False,
            True,
        ),
    }

    for layout_name, (boxes, is_single, is_dual_row) in slot_defs.items():
        ms = new_ss_canvas()
        d = ImageDraw.Draw(ms)
        fx0, fy0, fx1, fy1 = 42, 40, 980, 466
        # Outer 35mm filmstrip edge rails
        d.line([(fx0 * SS, fy0 * SS), (fx1 * SS, fy0 * SS)], fill=255, width=int(2.6 * SS))
        d.line([(fx0 * SS, fy1 * SS), (fx1 * SS, fy1 * SS)], fill=255, width=int(2.6 * SS))
        # Short vertical end-caps creating crisp filmstrip silhouette
        d.line([(fx0 * SS, fy0 * SS), (fx0 * SS, fy1 * SS)], fill=255, width=int(2.0 * SS))
        d.line([(fx1 * SS, fy0 * SS), (fx1 * SS, fy1 * SS)], fill=255, width=int(2.0 * SS))

        if not is_dual_row:
            # Classic single-strip rails (top y=40..74, bottom y=432..466)
            d.line([(fx0 * SS, 74 * SS), (fx1 * SS, 74 * SS)], fill=255, width=int(1.4 * SS))
            d.line([(fx0 * SS, 432 * SS), (fx1 * SS, 432 * SS)], fill=255, width=int(1.4 * SS))
            draw_sprocket_row(d, 58, 964, 57, sw=20, sh=15, step=38, radius=3.0, stroke=1.9)
            draw_sprocket_row(d, 58, 964, 449, sw=20, sh=15, step=38, radius=3.0, stroke=1.9)
            if is_single:
                draw_arrow_triangle_up(d, 70, 86, 3.6)
                d.text((80 * SS, 86 * SS), "01A", fill=255, font=font_sm, anchor="lm")
                d.text((511 * SS, 86 * SS), "MEMORY 400", fill=255, font=font_sm, anchor="mm")
                d.text((942 * SS, 86 * SS), "35MM", fill=255, font=font_sm, anchor="rm")
                draw_arrow_triangle_up(d, 952, 86, 3.6)
            else:
                draw_arrow_triangle_up(d, 70, 86, 3.6)
                d.text((80 * SS, 86 * SS), "01A", fill=255, font=font_sm, anchor="lm")
                draw_arrow_triangle_up(d, 532, 86, 3.6)
                d.text((542 * SS, 86 * SS), "02A", fill=255, font=font_sm, anchor="lm")
                d.text((956 * SS, 86 * SS), "MEMORY 400", fill=255, font=font_xs, anchor="rm")
        else:
            # Dual-strip contact sheet rails (top y=40..68, middle y=242..268, bottom y=438..466)
            d.line([(fx0 * SS, 68 * SS), (fx1 * SS, 68 * SS)], fill=255, width=int(1.3 * SS))
            d.line([(fx0 * SS, 242 * SS), (fx1 * SS, 242 * SS)], fill=255, width=int(1.3 * SS))
            d.line([(fx0 * SS, 266 * SS), (fx1 * SS, 266 * SS)], fill=255, width=int(1.3 * SS))
            d.line([(fx0 * SS, 440 * SS), (fx1 * SS, 440 * SS)], fill=255, width=int(1.3 * SS))
            draw_sprocket_row(d, 58, 964, 54, sw=19, sh=12, step=38, radius=2.6, stroke=1.8)
            draw_sprocket_row(d, 58, 964, 254, sw=19, sh=11, step=38, radius=2.5, stroke=1.7)
            draw_sprocket_row(d, 58, 964, 453, sw=19, sh=12, step=38, radius=2.6, stroke=1.8)
            # Crisp monospace frame numbers centered cleanly in gap above each aperture
            for i, (bx0, by0, bx1, by1) in enumerate(boxes, start=1):
                tag = f"{i:02d}A"
                ly = 78 if by0 < 200 else 276
                draw_arrow_triangle_up(d, bx0 + 8, ly, 3.0)
                d.text(((bx0 + 16) * SS, ly * SS), tag, fill=255, font=font_xs, anchor="lm")
            d.text((956 * SS, 78 * SS), "MEMORY 400", fill=255, font=font_xs, anchor="rm")
            d.text((956 * SS, 276 * SS), "35MM FILM", fill=255, font=font_xs, anchor="rm")

        draw_front_bottom_retro_brackets(d)

        masks_meta = []
        for idx, (x0, y0, x1, y1) in enumerate(boxes, start=1):
            r_gate = 12.0 if not is_dual_row else 9.0
            # Crisp 35mm film-gate border around aperture
            d.rounded_rectangle(
                (x0 * SS, y0 * SS, x1 * SS, y1 * SS),
                radius=r_gate * SS,
                outline=255,
                width=int(2.2 * SS),
            )
            mask_rgba = make_rounded_photo_mask_rgba(x0 + 2, y0 + 2, x1 - 2, y1 - 2, max(4.0, r_gate - 1.5))
            masks_meta.append(save_tight_crop(mask_rgba, f"{prefix}_mask_{layout_name}_{idx}.png"))

        frame_rgba = downsample_white_rgba(ms)
        overlay_meta = save_tight_crop(frame_rgba, f"{prefix}_frame_front_{layout_name}.png")
        layouts[layout_name] = {"frame": overlay_meta, "masks": masks_meta}

    # Back frame: Vintage cinema ticket double border with concave corner notches + mini sprockets
    bms = new_ss_canvas()
    bd = ImageDraw.Draw(bms)
    draw_notched_double_border(bd, 40, 680, 982, 1250, notch_r=26.0, outer_w=2.6, inner_gap=7.0, inner_w=1.3, dot_r=3.0)
    # 5 mini decorative film sprockets centered top & bottom
    draw_sprocket_row(bd, 415, 607, 706, sw=18, sh=11, step=36, radius=2.5, stroke=1.7)
    draw_sprocket_row(bd, 415, 607, 1224, sw=18, sh=11, step=36, radius=2.5, stroke=1.7)
    # Retro flanking lines next to mini sprockets
    bd.line([(128 * SS, 706 * SS), (392 * SS, 706 * SS)], fill=255, width=int(1.2 * SS))
    bd.line([(630 * SS, 706 * SS), (894 * SS, 706 * SS)], fill=255, width=int(1.2 * SS))
    bd.line([(128 * SS, 1224 * SS), (392 * SS, 1224 * SS)], fill=255, width=int(1.2 * SS))
    bd.line([(630 * SS, 1224 * SS), (894 * SS, 1224 * SS)], fill=255, width=int(1.2 * SS))
    # Subtle dashed divider beneath title
    draw_dashed_line(bd, 330, 692, 822, dash=12, gap=8, width=1.6)
    bd.text((130 * SS, 822 * SS), "35MM", fill=255, font=font_sm, anchor="lm")
    bd.text((892 * SS, 822 * SS), "NO. 01", fill=255, font=font_sm, anchor="rm")

    back_meta = save_tight_crop(downsample_white_rgba(bms), f"{prefix}_frame_back.png")

    return {
        "id": prefix,
        "display_name": "V2: Retro 35mm Filmstrip (Cinema Contact Sheet)",
        "psd_name": "WalletCard_Vintage_V2_Filmstrip_NoBG.psd",
        "title_fonts": ["CourierNewPS-BoldMT", "Bahnschrift", "Georgia-Bold", "Arial-BoldMT"],
        "italic_fonts": ["Georgia-Italic", "CourierNewPS-ItalicMT", "TimesNewRomanPS-ItalicMT"],
        "sans_fonts": ["CourierNewPS-BoldMT", "CourierNewPSMT", "Consolas"],
        "back_icon": "../heart_outline_white.png",
        "back_icon_size": [34, 34],
        "back_icon_cy": 1094,
        "front_title_pos": [82, 560, 74, 160],
        "front_love_pos": [940, 518, 30, 20],
        "front_names_pos": [940, 562, 28, 30],
        "back_title_pos": [511, 782, 48, 220],
        "back_msg_pos": [511, 862, 34, 148],
        "back_names_pos": [511, 1170, 27, 50],
        "frame_back": back_meta,
        "layouts": layouts,
    }


# ---------------------------------------------------------------------------
# Style 3: v3_postage — Vintage Scalloped Postage Stamp & Keepsake Postcard
# ---------------------------------------------------------------------------

def build_v3_postage(corner_tl: Image.Image) -> Dict[str, object]:
    prefix = "v3_postage"
    layouts: Dict[str, object] = {}

    def make_front_base() -> Image.Image:
        ms = new_ss_canvas()
        d = ImageDraw.Draw(ms)
        # Vintage postcard double beveled-corner outer border
        ox0, oy0, ox1, oy1 = 38, 34, 984, 608
        pts_o = beveled_rect_pts(ox0 * SS, oy0 * SS, ox1 * SS, oy1 * SS, 18 * SS)
        pts_i = beveled_rect_pts((ox0 + 6) * SS, (oy0 + 6) * SS, (ox1 - 6) * SS, (oy1 - 6) * SS, 14 * SS)
        d.line(pts_o + [pts_o[0]], fill=255, width=int(2.6 * SS), joint="curve")
        d.line(pts_i + [pts_i[0]], fill=255, width=int(1.3 * SS), joint="curve")

        # Tiny diamond corner ticks inside beveled outer corners
        for (tx, ty) in ((ox0 + 18, oy0 + 18), (ox1 - 18, oy0 + 18), (ox1 - 18, oy1 - 18), (ox0 + 18, oy1 - 18)):
            draw_diamond(d, tx * SS, ty * SS, 3.0 * SS)

        # Vintage dotted airmail divider at y=468 with tiny central diamond cluster
        draw_dotted_line(d, 74, 476, 468, spacing=11.0, r=1.6)
        draw_diamond(d, 496 * SS, 468 * SS, 2.8 * SS)
        draw_diamond(d, 511 * SS, 468 * SS, 4.4 * SS)
        draw_diamond(d, 526 * SS, 468 * SS, 2.8 * SS)
        draw_dotted_line(d, 546, 948, 468, spacing=11.0, r=1.6)
        return downsample_white_rgba(ms)

    slot_defs = {
        "1_Photo": (
            [(108, 56, 914, 446)],
            18.0, 5.2, 13.0,
        ),
        "2_Photos": (
            [(76, 60, 492, 442), (530, 60, 946, 442)],
            16.5, 4.8, 12.0,
        ),
        "4_Photos": (
            [
                (88, 56, 492, 240), (530, 56, 934, 240),
                (88, 260, 492, 444), (530, 260, 934, 444),
            ],
            14.5, 4.2, 10.5,
        ),
        "6_Photos": (
            [
                (76, 56, 344, 240), (377, 56, 645, 240), (678, 56, 946, 240),
                (76, 260, 344, 444), (377, 260, 645, 444), (678, 260, 946, 444),
            ],
            13.5, 3.8, 10.0,
        ),
    }

    for layout_name, (boxes, pitch, sr, inset) in slot_defs.items():
        frame_rgba = make_front_base()
        stamp_ms = new_ss_canvas()
        masks_meta = []
        for idx, (x0, y0, x1, y1) in enumerate(boxes, start=1):
            draw_scalloped_stamp_border(
                stamp_ms, x0, y0, x1, y1,
                pitch=pitch, scallop_r=sr, outer_stroke=2.4,
                inner_inset=inset, inner_stroke=1.5,
            )
            # Photo mask strictly inside the inner rectangle hairline
            mask_rgba = make_rect_photo_mask_rgba(
                x0 + inset + 1.0, y0 + inset + 1.0, x1 - inset - 1.0, y1 - inset - 1.0
            )
            masks_meta.append(save_tight_crop(mask_rgba, f"{prefix}_mask_{layout_name}_{idx}.png"))

        composite_alpha_max(frame_rgba, downsample_white_rgba(stamp_ms), (0, 0))
        overlay_meta = save_tight_crop(frame_rgba, f"{prefix}_frame_front_{layout_name}.png")
        layouts[layout_name] = {"frame": overlay_meta, "masks": masks_meta}

    # Back frame: matching vintage postcard double beveled border + subtle scaled corner filigree + dotted divider
    bms = new_ss_canvas()
    bd = ImageDraw.Draw(bms)
    bx0, by0, bx1, by1 = 38, 678, 984, 1252
    pts_o = beveled_rect_pts(bx0 * SS, by0 * SS, bx1 * SS, by1 * SS, 18 * SS)
    pts_i = beveled_rect_pts((bx0 + 6) * SS, (by0 + 6) * SS, (bx1 - 6) * SS, (by1 - 6) * SS, 14 * SS)
    bd.line(pts_o + [pts_o[0]], fill=255, width=int(2.6 * SS), joint="curve")
    bd.line(pts_i + [pts_i[0]], fill=255, width=int(1.3 * SS), joint="curve")

    draw_dotted_line(bd, 290, 480, 822, spacing=11.0, r=1.6)
    draw_diamond(bd, 511 * SS, 822 * SS, 4.2 * SS)
    draw_dotted_line(bd, 542, 732, 822, spacing=11.0, r=1.6)

    # Subtle bottom vintage dots flanking signature area (wide gap for 1-6 names)
    draw_dotted_line(bd, 185, 315, 1170, spacing=12.0, r=1.3)
    draw_dotted_line(bd, 707, 837, 1170, spacing=12.0, r=1.3)

    back_rgba = downsample_white_rgba(bms)
    # Place smaller delicate corner filigrees tucked cleanly inside the beveled postcard corners
    draw_four_corners(back_rgba, corner_tl, bx0 + 12, by0 + 12, bx1 - 12, by1 - 12, size_px=80, clear_margin=0)
    back_meta = save_tight_crop(back_rgba, f"{prefix}_frame_back.png")

    return {
        "id": prefix,
        "display_name": "V3: Vintage Postage Stamp (Keepsake Postcard)",
        "psd_name": "WalletCard_Vintage_V3_Postage_NoBG.psd",
        "title_fonts": ["BaskervilleOldFace", "BookmanOldStyle-Bold", "Georgia-Bold", "PalatinoLinotype-Bold"],
        "italic_fonts": ["Georgia-Italic", "PalatinoLinotype-Italic", "BookmanOldStyle-Italic"],
        "sans_fonts": ["Georgia", "BookmanOldStyle", "PalatinoLinotype-Roman"],
        "back_icon": "orn_laurel_heart.png",
        "back_icon_size": [108, 56],
        "back_icon_cy": 1096,
        "front_title_pos": [82, 558, 72, 160],
        "front_love_pos": [940, 516, 30, 20],
        "front_names_pos": [940, 560, 29, 15],
        "back_title_pos": [511, 782, 48, 220],
        "back_msg_pos": [511, 862, 34, 148],
        "back_names_pos": [511, 1172, 29, 30],
        "frame_back": back_meta,
        "layouts": layouts,
    }


def write_es3_manifest(spec: Dict[str, object], out_path: str) -> None:
    """Emit pure ES3 JS data include (no JSON.parse needed in Photoshop JSX)."""
    json_str = json.dumps(spec, indent=2, ensure_ascii=True)
    content = (
        "// Auto-generated by prepare_vintage_frames.py — DO NOT EDIT MANUALLY\r\n"
        "var VINTAGE_MANIFEST = " + json_str.replace("\n", "\r\n") + ";\r\n"
    )
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        f.write(content)
    print(f"Manifest saved: {out_path}")


def main() -> None:
    os.makedirs(VINTAGE_DIR, exist_ok=True)
    raw = ensure_raw_ornaments()

    corner_tl = extract_white_engraving_rgba(
        raw["corner_filigree"],
        os.path.join(VINTAGE_DIR, "orn_corner_filigree.png"),
        is_corner_tl=True,
    )
    divider = extract_white_engraving_rgba(
        raw["divider_flourish"],
        os.path.join(VINTAGE_DIR, "orn_divider_flourish.png"),
    )
    extract_white_engraving_rgba(
        raw["laurel_heart"],
        os.path.join(VINTAGE_DIR, "orn_laurel_heart.png"),
    )

    print("Building v1_heirloom...")
    s1 = build_v1_heirloom(corner_tl, divider)
    print("Building v2_filmstrip...")
    s2 = build_v2_filmstrip()
    print("Building v3_postage...")
    s3 = build_v3_postage(corner_tl)

    spec = {
        "canvas": {"w": CANVAS_W, "h": CANVAS_H, "dpi": DPI},
        "styles": [s1, s2, s3],
    }

    spec_path = os.path.join(VINTAGE_DIR, "vintage_spec.json")
    with open(spec_path, "w", encoding="utf-8") as f:
        json.dump(spec, f, indent=2, ensure_ascii=False)
    print(f"Spec JSON saved: {spec_path}")

    write_es3_manifest(spec, os.path.join(VINTAGE_DIR, "vintage_manifest.jsxinc"))
    print("DONE: All 3 vintage creative frame asset packs prepared.")


if __name__ == "__main__":
    main()
