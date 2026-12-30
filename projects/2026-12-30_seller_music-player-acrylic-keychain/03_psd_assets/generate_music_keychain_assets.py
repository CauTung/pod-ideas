#!/usr/bin/env python3
"""Generate 4x supersampled 300-DPI parametric RGBA assets for the
Music Player Clear Acrylic Keychain (Square Photo + Vinyl Disc x Black/White UI, NO Spotify code).
Factory template: D:\\Con Quạ\\1 layer - 1 side - Custom shaped Keychain (M) - FS (1).psd (1200x2400 @ 300 DPI).

All disk I/O via PIL.Image (Unicode-safe on Windows). Zero AI calls.
"""
from __future__ import annotations

import math
import shutil
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image, ImageDraw

PROJ = Path(r"D:\Tài Liệu\pod-ideas\projects\2026-12-30_seller_music-player-acrylic-keychain")
ASSETS_DIR = PROJ / "03_psd_assets" / "assets"
PREVIEWS_DIR = PROJ / "03_psd_assets" / "previews"
OUT_DIR = PROJ / "04_psd_output"

SRC_SAMPLE_PHOTO = Path(
    r"D:\Tài Liệu\pod-ideas\projects\2026-12-30_seller_acrylic-photo-keychain\03_psd_assets\assets\sample_couple_photo.png"
)

W, H = 1200, 2400
SS = 4  # 4x supersampling (4800 x 9600 raster -> Lanczos 1200 x 2400)

# Factory die-cut geometry inside yellow safe zones (top y=47..1152, bot y=1247..2353)
CX = 600
BODY_X0, BODY_X1 = 272, 928       # width = 656 px
BODY_Y0, BODY_Y1 = 158, 1140      # height = 982 px
BODY_R = 42
TAB_CY = 121
TAB_R_OUTER = 61                  # top edge y = 60
TAB_R_INNER = 19                  # hang hole R=19 -> D=38px = 0.127 in >= 0.09 in; wall=42px = 0.140 in
DESIGN_DY = 1200

# Media artwork zone (centered at X=600, Y=1688)
SQ_X0, SQ_Y0, SQ_X1, SQ_Y1 = 316, 1404, 884, 1972  # 568 x 568 square
SQ_R = 26
VINYL_CX, VINYL_CY = 600, 1688
VINYL_R_OUT = 268                                   # 536 x 536 outer disc
VINYL_R_IN = 142                                    # center photo opening (alpha=0)
VINYL_MASK_R = 145                                  # +3px bleed under disc inner lip!


def make_keychain_mask(dy: int, with_hole: bool = True) -> Image.Image:
    """4x supersampled AA mask (L mode, 1200x2400)."""
    sw, sh = W * SS, H * SS
    mask = Image.new("L", (sw, sh), 0)
    draw = ImageDraw.Draw(mask)

    cx = CX * SS
    bx0, bx1 = BODY_X0 * SS, BODY_X1 * SS
    by0, by1 = (BODY_Y0 + dy) * SS, (BODY_Y1 + dy) * SS
    br = BODY_R * SS

    tcy = (TAB_CY + dy) * SS
    tr_out = TAB_R_OUTER * SS
    tr_in = TAB_R_INNER * SS

    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=br, fill=255)
    bridge_x0 = cx - tr_out
    bridge_x1 = cx + tr_out
    draw.rectangle([bridge_x0, tcy, bridge_x1, by0 + br], fill=255)

    fr = 20 * SS
    for side in (-1, 1):
        if side == -1:
            x_wall = bridge_x0
            draw.rectangle([x_wall - fr, by0 - fr, x_wall, by0], fill=255)
            draw.ellipse([x_wall - 2 * fr, by0 - 2 * fr, x_wall, by0], fill=0)
        else:
            x_wall = bridge_x1
            draw.rectangle([x_wall, by0 - fr, x_wall + fr, by0], fill=255)
            draw.ellipse([x_wall, by0 - 2 * fr, x_wall + 2 * fr, by0], fill=0)

    draw.ellipse([cx - tr_out, tcy - tr_out, cx + tr_out, tcy + tr_out], fill=255)
    if with_hole:
        draw.ellipse([cx - tr_in, tcy - tr_in, cx + tr_in, tcy + tr_in], fill=0)

    return mask.resize((W, H), Image.LANCZOS)


def solid_rgba_from_mask(mask: Image.Image, rgb: Tuple[int, int, int], alpha_scale: float = 1.0) -> Image.Image:
    a = np.asarray(mask, dtype=np.float32) * alpha_scale
    out = np.zeros((H, W, 4), dtype=np.uint8)
    out[..., 0] = rgb[0]
    out[..., 1] = rgb[1]
    out[..., 2] = rgb[2]
    out[..., 3] = np.clip(np.round(a), 0, 255).astype(np.uint8)
    return Image.fromarray(out, mode="RGBA")


def build_clear_preview_body(design_mask: Image.Image) -> Image.Image:
    """Subtle frosted clear acrylic body for QA preview ONLY (hidden by default in PSD)."""
    m_np = np.asarray(design_mask, dtype=np.float32) / 255.0
    # Slight bright glass edge contour using distance gradient
    from scipy import ndimage

    inside = m_np > 0.5
    dist = ndimage.distance_transform_edt(inside)
    edge_hi = np.clip(1.0 - np.abs(dist - 2.0) / 3.0, 0.0, 1.0) * inside

    out = np.zeros((H, W, 4), dtype=np.uint8)
    out[..., 0] = 248
    out[..., 1] = 249
    out[..., 2] = 250
    alpha = m_np * 0.16 + edge_hi * 0.55
    out[..., 3] = np.clip(np.round(alpha * 255.0), 0, 255).astype(np.uint8)
    return Image.fromarray(out, mode="RGBA")


def build_photo_mask_square() -> Image.Image:
    sw, sh = W * SS, H * SS
    m = Image.new("L", (sw, sh), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([SQ_X0 * SS, SQ_Y0 * SS, SQ_X1 * SS, SQ_Y1 * SS], radius=SQ_R * SS, fill=255)
    m_1x = m.resize((W, H), Image.LANCZOS)
    return solid_rgba_from_mask(m_1x, (180, 180, 180))


def build_photo_mask_vinyl() -> Image.Image:
    sw, sh = W * SS, H * SS
    m = Image.new("L", (sw, sh), 0)
    d = ImageDraw.Draw(m)
    r = VINYL_MASK_R * SS
    d.ellipse([VINYL_CX * SS - r, VINYL_CY * SS - r, VINYL_CX * SS + r, VINYL_CY * SS + r], fill=255)
    m_1x = m.resize((W, H), Image.LANCZOS)
    return solid_rgba_from_mask(m_1x, (180, 180, 180))


def build_vinyl_disc_ring() -> Image.Image:
    """Photorealistic 4x-supersampled matte black grooved vinyl record disc (R_out=268, hollow R_in=142)."""
    # Render tight bounding ROI at 4x for crisp concentric grooves & fast execution
    pad = 8
    size_1x = (VINYL_R_OUT + pad) * 2
    size_hi = size_1x * SS
    half = size_hi / 2.0
    yy, xx = np.mgrid[0:size_hi, 0:size_hi].astype(np.float32)
    dx = (xx - half) / SS
    dy = (yy - half) / SS
    r = np.hypot(dx, dy)
    ang = np.arctan2(dy, dx)

    # Anti-aliased outer & inner circular masks (1.0px smooth edge at 1x)
    a_out = np.clip((VINYL_R_OUT + 0.5 - r), 0.0, 1.0)
    a_in = np.clip((r - (VINYL_R_IN - 0.5)), 0.0, 1.0)
    alpha = a_out * a_in

    # Base matte charcoal-black vinyl (#18181C)
    lum = np.full_like(r, 24.0)

    # Concentric micro-grooves between R=154 and R=260
    in_grooves = (r >= 154.0) & (r <= 261.0)
    g1 = np.sin(r * 2.15) * 4.2
    g2 = np.sin(r * 0.72 + 1.1) * 2.8
    # Subtle track break gaps (2 quiet rings like real LP pressing)
    track_gap = np.exp(-((r - 196.0) / 1.5) ** 2) + np.exp(-((r - 231.0) / 1.4) ** 2)
    lum = np.where(in_grooves, lum + g1 + g2 - track_gap * 5.0, lum)

    # Smooth diagonal satin-vinyl specular sheen lobes (upper-right & lower-left, typical real vinyl!)
    sheen_a = np.cos(2.0 * (ang + 0.78))  # peaks at -45 deg (UR) & +135 deg (LL)
    sheen = (np.clip(sheen_a, 0.0, 1.0) ** 3.2) * 34.0
    sheen_band = np.clip((r - 148.0) / 16.0, 0.0, 1.0) * np.clip((266.0 - r) / 8.0, 0.0, 1.0)
    lum += sheen * sheen_band

    # Subtle glossy inner bevel ring (R=142..149) framing the circular couple photo cleanly
    inner_lip = np.exp(-((r - 145.5) / 2.2) ** 2) * 18.0
    lum += inner_lip

    # Tiny bright specular rim along outer bevel (R=265.5..268)
    outer_rim = np.exp(-((r - 266.5) / 1.6) ** 2) * 26.0
    lum += outer_rim

    # Slight dark dead-wax runout groove ring just outside label (R=149..154)
    dead_wax = np.exp(-((r - 151.5) / 1.8) ** 2) * 8.0
    lum -= dead_wax

    # Faint warm-cool neutrality matching matte black vinyl
    rgb_r = np.clip(lum, 10.0, 115.0)
    rgb_g = np.clip(lum, 10.0, 115.0)
    rgb_b = np.clip(lum + 3.0, 12.0, 122.0)

    roi_hi = np.dstack([rgb_r, rgb_g, rgb_b, alpha * 255.0]).astype(np.uint8)
    roi_1x = Image.fromarray(roi_hi, mode="RGBA").resize((size_1x, size_1x), Image.LANCZOS)

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.paste(roi_1x, (VINYL_CX - size_1x // 2, VINYL_CY - size_1x // 2), roi_1x)
    return canvas


def draw_heart(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float, color: Tuple[int, int, int, int]) -> None:
    """Smooth parametric heart polygon."""
    pts = []
    steps = 64
    for i in range(steps):
        t = (i / steps) * 2.0 * math.pi
        x = 16.0 * (math.sin(t) ** 3)
        y = -(13.0 * math.cos(t) - 5.0 * math.cos(2.0 * t) - 2.0 * math.cos(3.0 * t) - math.cos(4.0 * t))
        pts.append((cx + x * (size / 17.5), cy + y * (size / 17.5)))
    draw.polygon(pts, fill=color)


def draw_shuffle_icon(draw: ImageDraw.ImageDraw, cx: float, cy: float, s: float, lw: int, color: Tuple[int, int, int, int]) -> None:
    """Clean minimalist shuffle arrows (safe-generic)."""
    x0, x1 = cx - s * 1.15, cx + s * 0.95
    y_top, y_bot = cy - s * 0.62, cy + s * 0.62
    # Crossing paths
    draw.line([(x0, y_top), (cx - s * 0.35, y_top), (cx + s * 0.35, y_bot), (x1, y_bot)], fill=color, width=lw, joint="curve")
    draw.line([(x0, y_bot), (cx - s * 0.35, y_bot), (cx + s * 0.35, y_top), (x1, y_top)], fill=color, width=lw, joint="curve")
    # Arrowheads
    ah = s * 0.34
    draw.polygon([(x1 + s * 0.25, y_top), (x1 - ah * 0.55, y_top - ah * 0.72), (x1 - ah * 0.55, y_top + ah * 0.72)], fill=color)
    draw.polygon([(x1 + s * 0.25, y_bot), (x1 - ah * 0.55, y_bot - ah * 0.72), (x1 - ah * 0.55, y_bot + ah * 0.72)], fill=color)


def draw_repeat_icon(draw: ImageDraw.ImageDraw, cx: float, cy: float, s: float, lw: int, color: Tuple[int, int, int, int]) -> None:
    """Clean minimalist rounded-rect repeat loop with 2 arrowheads."""
    x0, x1 = cx - s * 1.05, cx + s * 1.05
    y0, y1 = cy - s * 0.60, cy + s * 0.60
    r = s * 0.34
    # Rounded rectangle outline, then small clean gaps near arrow heads
    draw.rounded_rectangle([x0, y0, x1, y1], radius=r, outline=color, width=lw)
    # Clear small breaks before arrowheads
    draw.rectangle([cx + s * 0.05, y0 - lw, cx + s * 0.35, y0 + lw], fill=(0, 0, 0, 0))
    draw.rectangle([cx - s * 0.35, y1 - lw, cx - s * 0.05, y1 + lw], fill=(0, 0, 0, 0))
    ah = s * 0.32
    draw.polygon([(cx + s * 0.42, y0), (cx + s * 0.02, y0 - ah * 0.72), (cx + s * 0.02, y0 + ah * 0.72)], fill=color)
    draw.polygon([(cx - s * 0.42, y1), (cx - s * 0.02, y1 - ah * 0.72), (cx - s * 0.02, y1 + ah * 0.72)], fill=color)


def draw_skip_icon(draw: ImageDraw.ImageDraw, cx: float, cy: float, s: float, direction: int, color: Tuple[int, int, int, int]) -> None:
    """Double-triangle fast-forward / rewind playback icon (direction=+1 Next, -1 Previous)."""
    # Matches the crisp clean twin-triangle look in Concept 01
    h = s * 0.78
    w = s * 0.76
    if direction == 1:
        # Two right-pointing triangles
        t1 = [(cx - w * 0.92, cy - h), (cx - w * 0.92, cy + h), (cx + w * 0.04, cy)]
        t2 = [(cx + w * 0.04, cy - h), (cx + w * 0.04, cy + h), (cx + w * 1.00, cy)]
    else:
        t1 = [(cx + w * 0.92, cy - h), (cx + w * 0.92, cy + h), (cx - w * 0.04, cy)]
        t2 = [(cx - w * 0.04, cy - h), (cx - w * 0.04, cy + h), (cx - w * 1.00, cy)]
    draw.polygon(t1, fill=color)
    draw.polygon(t2, fill=color)


def build_music_player_ui(rgb: Tuple[int, int, int]) -> Image.Image:
    """4x-supersampled safe-generic Music Player UI (NO Spotify code!).
    Solid circular Pause button has TRUE alpha=0 transparent vertical pause bars
    so the clear acrylic / stone behind shines straight through!
    """
    sw, sh = W * SS, H * SS
    im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = (rgb[0], rgb[1], rgb[2], 255)
    col_soft = (rgb[0], rgb[1], rgb[2], 145)  # subtle unplayed progress track

    # 1. Small heart icon aligned right of the subtitle row ("May & Andrew")
    draw_heart(d, 864 * SS, 2088 * SS, 14.5 * SS, col)

    # 2. Horizontal progress bar (X=318..882, Y=2138, thick=4.5px) + scrubber dot (X=610, R=9px)
    py = 2138 * SS
    bar_h = 4.6 * SS
    x_start, x_end = 318 * SS, 882 * SS
    x_dot = 610 * SS
    # Unplayed track
    d.rounded_rectangle([x_dot, py - bar_h / 2, x_end, py + bar_h / 2], radius=bar_h / 2, fill=col_soft)
    # Played track
    d.rounded_rectangle([x_start, py - bar_h / 2, x_dot, py + bar_h / 2], radius=bar_h / 2, fill=col)
    # Scrubber dot
    dr_dot = 9.0 * SS
    d.ellipse([x_dot - dr_dot, py - dr_dot, x_dot + dr_dot, py + dr_dot], fill=col)

    # 3. Five centered playback controls at Y=2232
    cy_btn = 2232 * SS
    draw_shuffle_icon(d, 344 * SS, cy_btn, 16.5 * SS, int(round(3.6 * SS)), col)
    draw_skip_icon(d, 458 * SS, cy_btn, 22.0 * SS, -1, col)

    # Solid circular Pause button (R=44px) with TRUE alpha=0 transparent vertical pause bars
    r_p = 44 * SS
    d.ellipse([600 * SS - r_p, cy_btn - r_p, 600 * SS + r_p, cy_btn + r_p], fill=col)
    bar_w = 10.5 * SS
    bar_half_h = 17.5 * SS
    gap_half = 8.0 * SS
    d.rounded_rectangle(
        [600 * SS - gap_half - bar_w, cy_btn - bar_half_h, 600 * SS - gap_half, cy_btn + bar_half_h],
        radius=2.5 * SS,
        fill=(0, 0, 0, 0),
    )
    d.rounded_rectangle(
        [600 * SS + gap_half, cy_btn - bar_half_h, 600 * SS + gap_half + bar_w, cy_btn + bar_half_h],
        radius=2.5 * SS,
        fill=(0, 0, 0, 0),
    )

    draw_skip_icon(d, 742 * SS, cy_btn, 22.0 * SS, 1, col)
    draw_repeat_icon(d, 856 * SS, cy_btn, 17.0 * SS, int(round(3.6 * SS)), col)

    return im.resize((W, H), Image.LANCZOS)


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Die-cut masks & FILE CUT
    cut_top = make_keychain_mask(0, with_hole=True)
    cut_bot = make_keychain_mask(DESIGN_DY, with_hole=True)

    file_cut = solid_rgba_from_mask(cut_top, (0, 0, 0))
    file_cut.save(ASSETS_DIR / "file_cut_solid_black.png", "PNG", optimize=True)

    design_mask = solid_rgba_from_mask(cut_bot, (255, 255, 255))
    design_mask.save(ASSETS_DIR / "diecut_design_mask.png", "PNG", optimize=True)

    # Combined mask (both top FILE CUT and bottom FILE DESIGN) for run_and_verify_psd.py outside-diecut audit
    comb_a = np.maximum(np.asarray(cut_top, dtype=np.uint8), np.asarray(cut_bot, dtype=np.uint8))
    combined_mask = Image.fromarray(np.dstack([np.full((H, W, 3), 255, dtype=np.uint8), comb_a]), mode="RGBA")
    combined_mask.save(ASSETS_DIR / "combined_diecut_mask.png", "PNG", optimize=True)

    # Clear acrylic preview helper layer (hidden by default inside PSD)
    build_clear_preview_body(cut_bot).save(ASSETS_DIR / "body_clear_preview.png", "PNG", optimize=True)

    # 2. Sample couple photo
    if SRC_SAMPLE_PHOTO.exists():
        shutil.copy2(SRC_SAMPLE_PHOTO, ASSETS_DIR / "sample_couple_photo.png")
    else:
        raise FileNotFoundError(f"Missing reusable sample photo: {SRC_SAMPLE_PHOTO}")

    # 3. Two photo slot masks (Square + Vinyl Disc with +3px lip tuck!)
    build_photo_mask_square().save(ASSETS_DIR / "photo_mask_square.png", "PNG", optimize=True)
    build_photo_mask_vinyl().save(ASSETS_DIR / "photo_mask_vinyl.png", "PNG", optimize=True)

    # 4. Matte black grooved vinyl disc ring
    build_vinyl_disc_ring().save(ASSETS_DIR / "vinyl_disc_ring.png", "PNG", optimize=True)

    # 5. Two safe-generic Music Player UI layers (Black #16161A, White #F8F8F6, NO Spotify code)
    build_music_player_ui((22, 22, 26)).save(ASSETS_DIR / "music_player_ui_black.png", "PNG", optimize=True)
    build_music_player_ui((248, 248, 246)).save(ASSETS_DIR / "music_player_ui_white.png", "PNG", optimize=True)

    # Verify zero bleed outside diecut_design_mask on UI/vinyl/masks
    dm = np.asarray(cut_bot, dtype=np.uint8) == 0
    for fn in ["photo_mask_square.png", "photo_mask_vinyl.png", "vinyl_disc_ring.png",
               "music_player_ui_black.png", "music_player_ui_white.png"]:
        arr = np.asarray(Image.open(ASSETS_DIR / fn).convert("RGBA"))
        outside = int((arr[..., 3][dm] > 0).sum())
        print(f"  [CHECK] {fn}: outside_diecut_px={outside}")

    print("[OK] Generated all 4x supersampled 300-DPI assets in:", ASSETS_DIR)


if __name__ == "__main__":
    main()
