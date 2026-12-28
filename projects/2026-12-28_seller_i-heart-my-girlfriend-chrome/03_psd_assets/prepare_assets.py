"""Generate razor-sharp 300 DPI (4500x5400) modular RGBA assets for the Y2K Chrome
"I [Heart] My Girlfriend" personalized photo-heart shirt template across 4 colorways:
  1. Hot Pink     (1.psd)
  2. Royal Blue   (2.psd)
  3. Crimson Red  (3.psd)
  4. Silver Chrome (4.psd)

All I/O goes strictly through PIL.Image (safe for Unicode/Vietnamese paths on Windows).
OpenCV (cv2) and SciPy operate strictly on numpy arrays in RAM.
"""

from __future__ import annotations

import math
import os
from pathlib import Path
from typing import Dict, List, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# Standard apparel DTG canvas (matches photoshop-agent & pod-idea-studio)
CANVAS_W = 4500
CANVAS_H = 5400
DPI = 300

# Square artwork bounding box centered neatly inside 4500x5400
# Leaves comfortable top/bottom margin for DTG print & clean framing
ART_SIZE = 4080
ART_X0 = (CANVAS_W - ART_SIZE) // 2   # 210
ART_Y0 = 610

OUT_DIR = Path(__file__).resolve().parent / "assets"
PREVIEW_DIR = Path(__file__).resolve().parent / "previews"

# Supersampled working resolution for silky vector-grade curves
# (2040 -> 4080 exact 2x upscale, fast SDF math & ultra-crisp anti-aliasing)
WORK_SIZE = 2040
SCALE = ART_SIZE / WORK_SIZE  # 2.0

# Exact color palettes sampled from seller_reference.jpg
COLORWAYS: List[Dict] = [
    {
        "id": "1",
        "key": "pink",
        "label": "Hot Pink",
        "primary": (212, 18, 108),       # vivid magenta-pink
        "bright": (255, 118, 185),       # hot pink highlight
        "deep": (122, 0, 56),            # deep berry chrome shadow
        "stroke": (222, 22, 114),        # outer sticker contour pink
        "silver_tint": (245, 240, 244),
    },
    {
        "id": "2",
        "key": "blue",
        "label": "Royal Blue",
        "primary": (16, 68, 198),
        "bright": (105, 168, 255),
        "deep": (0, 26, 110),
        "stroke": (14, 62, 188),
        "silver_tint": (238, 243, 252),
    },
    {
        "id": "3",
        "key": "red",
        "label": "Crimson Red",
        "primary": (205, 14, 24),
        "bright": (255, 110, 115),
        "deep": (108, 0, 8),
        "stroke": (206, 16, 26),
        "silver_tint": (248, 240, 240),
    },
    {
        "id": "4",
        "key": "silver",
        "label": "Silver Chrome",
        "primary": (132, 134, 140),
        "bright": (242, 244, 248),
        "deep": (52, 54, 60),
        "stroke": (120, 122, 128),
        "silver_tint": (245, 246, 248),
    },
]

# Preferred thick italic serif font matching Seller's reference
FONT_CANDIDATES = [
    r"C:\Windows\Fonts\BOOKOSBI.TTF",   # Bookman Old Style Bold Italic
    r"C:\Windows\Fonts\georgiaz.ttf",   # Georgia Bold Italic
    r"C:\Windows\Fonts\timesbi.ttf",    # Times New Roman Bold Italic
]


def load_font(size_px: int) -> ImageFont.FreeTypeFont:
    for fp in FONT_CANDIDATES:
        if os.path.isfile(fp):
            return ImageFont.truetype(fp, size=size_px)
    raise FileNotFoundError("No bold italic serif font found in C:\\Windows\\Fonts")


def place_on_canvas(img_work_rgba: Image.Image, target_w: int = CANVAS_W, target_h: int = CANVAS_H) -> Image.Image:
    """Upscale square WORK_SIZE artwork cleanly to ART_SIZE and paste onto CANVAS_WxCANVAS_H."""
    art = img_work_rgba.resize((ART_SIZE, ART_SIZE), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    canvas.paste(art, (ART_X0, ART_Y0), art)
    return canvas


def build_heart_polyline(n_samples: int = 1600) -> np.ndarray:
    """Generate smooth classic plump Y2K photo-heart contour in normalized [0..1] coords.

    Matched directly to _tmp_ref_grid.png with slightly softened bottom tip and wider cheeks.
    """
    t = np.linspace(0, 2.0 * math.pi, n_samples, endpoint=False)
    hx = 16.0 * np.sin(t) ** 3
    hy = -(13.0 * np.cos(t) - 5.0 * np.cos(2.0 * t) - 2.0 * np.cos(3.0 * t) - np.cos(4.0 * t))

    hx = hx / np.max(np.abs(hx))
    hy = (hy - hy.min()) / (hy.max() - hy.min())
    # Soften sharp needle tip slightly by pulling bottom 4% upward smoothly
    hy = hy - 0.032 * np.power(np.clip(hy, 0.0, 1.0), 8.0)
    hy = (hy - hy.min()) / (hy.max() - hy.min())

    cx = 0.602
    half_w = 0.314
    top_y = 0.092
    bot_y = 0.650

    u = cx + hx * half_w
    v = top_y + hy * (bot_y - top_y)
    return np.stack([u, v], axis=1)


def compute_mask_sdf(mask_bool: np.ndarray) -> np.ndarray:
    """Signed distance transform in pixels: >0 inside mask, <0 outside mask."""
    m = mask_bool.astype(np.uint8)
    dist_in = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    dist_out = cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)
    return dist_in - dist_out


def smoothstep(edge0: float, edge1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - edge0) / max(1e-6, (edge1 - edge0)), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def chrome_palette_map(
    refl: np.ndarray,
    deep: Tuple[int, int, int],
    primary: Tuple[int, int, int],
    bright: Tuple[int, int, int],
    white: Tuple[int, int, int] = (255, 255, 255),
) -> np.ndarray:
    """Map reflection value in [0, 1] through a rich multi-band Y2K metallic chrome ramp."""
    r = np.clip(refl, 0.0, 1.0)
    d = np.array(deep, dtype=np.float32)
    p = np.array(primary, dtype=np.float32)
    b = np.array(bright, dtype=np.float32)
    w = np.array(white, dtype=np.float32)

    # Piecewise chrome stops (creates classic dark-band / bright-band liquid metal look)
    out = np.zeros((*r.shape, 3), dtype=np.float32)
    s1 = np.clip(r / 0.28, 0.0, 1.0)[..., None]
    s2 = np.clip((r - 0.28) / 0.28, 0.0, 1.0)[..., None]
    s3 = np.clip((r - 0.56) / 0.26, 0.0, 1.0)[..., None]
    s4 = np.clip((r - 0.82) / 0.18, 0.0, 1.0)[..., None]

    c01 = d * (1.0 - s1) + p * s1
    c12 = p * (1.0 - s2) + b * s2
    c23 = b * (1.0 - s3) + w * s3
    c34 = w * (1.0 - s4) + w * s4

    out = np.where(r[..., None] < 0.28, c01, out)
    out = np.where((r[..., None] >= 0.28) & (r[..., None] < 0.56), c12, out)
    out = np.where((r[..., None] >= 0.56) & (r[..., None] < 0.82), c23, out)
    out = np.where(r[..., None] >= 0.82, c34, out)
    return out


def render_tube_chrome(
    sdf: np.ndarray,
    tube_half_px: float,
    white_rim_px: float,
    black_stroke_px: float,
    color_stroke_px: float,
    cw: Dict,
) -> Image.Image:
    """Render a rich juicy 3D metallic tubular heart rim with silky Y2K chrome highlights."""
    dist = sdf
    h, w = dist.shape

    # Normalized radial coordinate inside metallic tube: 0 at crest, 1 at edge
    u = np.clip(dist / tube_half_px, 0.0, 1.5)
    nz = np.sqrt(np.clip(1.0 - np.minimum(u, 1.0) ** 2, 0.0, 1.0))

    gy, gx = np.gradient(cv2.GaussianBlur(dist, (5, 5), 1.0))
    gnorm = np.sqrt(gx * gx + gy * gy) + 1e-6
    nx = (gx / gnorm) * np.minimum(u, 1.0)
    ny = (gy / gnorm) * np.minimum(u, 1.0)

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # Rich Y2K metallic dual-band wave with strong color saturation (less washed-out white!)
    env_angle = (ny * 0.85 + nx * 0.42) + 0.34 * np.sin((xx * 0.0072) + (yy * 0.0055))
    band = 0.46 + 0.44 * np.cos(env_angle * 4.6 - 0.35)
    # Narrow glossy highlight thread running along tube spine (signature look of reference!)
    crest = np.exp(-((u - 0.22) / 0.14) ** 2) * 0.56
    edge_dark = smoothstep(0.58, 0.99, u) * 0.62
    specular = np.clip((nz * 0.70 - ny * 0.52 - nx * 0.24), 0.0, 1.0) ** 6.0 * 0.78
    # Keep midtone vivid instead of clipping all over to white
    refl = np.clip(band * 0.62 + crest * 0.44 + specular * 0.72 - edge_dark, 0.0, 0.96)

    streak = np.clip(np.cos((xx - yy * 0.85) * 0.0095 + 0.4) * 0.5 + 0.5, 0.0, 1.0) ** 7.0
    refl = np.clip(refl + streak * 0.32 * nz, 0.0, 1.0)

    # Remap so pure white only pops on thin specular highlights (~>0.82)
    rgb_metal = chrome_palette_map(refl, cw["deep"], cw["primary"], cw["bright"], (255, 255, 255))

    inner_bevel = smoothstep(0.84, 0.99, u)[..., None]
    rgb_metal = rgb_metal * (1.0 - inner_bevel * 0.62)

    d_metal_end = tube_half_px
    d_white_end = d_metal_end + white_rim_px
    d_black_end = d_white_end + black_stroke_px
    d_color_end = d_black_end + color_stroke_px

    aa = 2.0
    a_total = 1.0 - smoothstep(d_color_end - aa, d_color_end + aa, dist)
    a_black = 1.0 - smoothstep(d_black_end - aa, d_black_end + aa, dist)
    a_white = 1.0 - smoothstep(d_white_end - aa, d_white_end + aa, dist)
    a_metal = 1.0 - smoothstep(d_metal_end - aa, d_metal_end + aa, dist)

    out_rgb = np.array(cw["stroke"], dtype=np.float32) * np.ones((h, w, 3), dtype=np.float32)
    out_rgb = out_rgb * (1.0 - a_black[..., None]) + np.array((8, 8, 10), dtype=np.float32) * a_black[..., None]
    out_rgb = out_rgb * (1.0 - a_white[..., None]) + np.array((250, 250, 252), dtype=np.float32) * a_white[..., None]
    out_rgb = out_rgb * (1.0 - a_metal[..., None]) + rgb_metal * a_metal[..., None]

    rgba = np.dstack([
        np.clip(out_rgb, 0, 255).astype(np.uint8),
        np.clip(a_total * 255.0, 0, 255).astype(np.uint8),
    ])
    return Image.fromarray(rgba, mode="RGBA")


def build_heart_assets() -> Tuple[Image.Image, Dict[str, Image.Image]]:
    """Build exact interior photo clipping mask + 4 chrome tubular heart rim overlays."""
    pts = build_heart_polyline(1400)
    px_pts = [(float(u * WORK_SIZE), float(v * WORK_SIZE)) for u, v in pts]

    # Filled heart centerline mask
    filled = Image.new("L", (WORK_SIZE, WORK_SIZE), 0)
    ImageDraw.Draw(filled).polygon(px_pts, fill=255)
    filled_arr = np.array(filled) > 127

    # Exact Euclidean signed distance to heart centerline
    sdf_filled = compute_mask_sdf(filled_arr)
    dist_center = np.abs(sdf_filled)

    # Tube half-width: ~68 px at WORK_SIZE (2040) -> 136 px radius = 272 px wide on 4080 art!
    tube_half = 58.0
    white_rim = 7.0
    black_stroke = 11.0
    color_stroke = 15.0

    # Photo clipping mask = interior of heart + slight tuck underneath tube (+24 px overlap)
    # so there is NEVER a white hairline gap between customer photo and chrome rim!
    interior_mask = (sdf_filled >= -24.0)
    # Smooth anti-aliased edge
    interior_alpha = smoothstep(-26.0, -21.0, sdf_filled)
    interior_rgba = np.zeros((WORK_SIZE, WORK_SIZE, 4), dtype=np.uint8)
    interior_rgba[..., 0:3] = 255
    interior_rgba[..., 3] = np.clip(interior_alpha * 255.0, 0, 255).astype(np.uint8)
    interior_img = Image.fromarray(interior_rgba, mode="RGBA")

    rims: Dict[str, Image.Image] = {}
    for cw in COLORWAYS:
        # Inner edge only gets thin black/white seal; outer edge gets crisp full double sticker rim
        raw = render_tube_chrome(dist_center, tube_half, white_rim, black_stroke, color_stroke, cw)
        arr = np.array(raw).astype(np.float32)

        # Cleanly shave thick outer pink/black border off the *inside* cavity of the heart
        # leaving a tight crisp 9px white+black inner seam against the photo!
        inside_cut_end = tube_half + 9.0
        inside_trim = np.where(sdf_filled > 0, 1.0 - smoothstep(inside_cut_end - 2.0, inside_cut_end + 1.5, dist_center), 1.0)
        arr[..., 3] *= inside_trim
        rims[cw["key"]] = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGBA")

    return interior_img, rims


def apply_sticker_contours(
    fill_rgba: Image.Image,
    white_px: float,
    black_px: float,
    color_px: float,
    stroke_rgb: Tuple[int, int, int],
) -> Image.Image:
    """Wrap any crisp RGBA foreground layer with classic Y2K white -> black -> colored sticker borders."""
    arr = np.array(fill_rgba).astype(np.float32)
    alpha = arr[..., 3] / 255.0
    fg_mask = alpha > 0.35

    dist_out = cv2.distanceTransform((~fg_mask).astype(np.uint8), cv2.DIST_L2, 5)
    aa = 1.6
    a_white = 1.0 - smoothstep(white_px - aa, white_px + aa, dist_out)
    a_black = 1.0 - smoothstep(white_px + black_px - aa, white_px + black_px + aa, dist_out)
    a_color = 1.0 - smoothstep(white_px + black_px + color_px - aa, white_px + black_px + color_px + aa, dist_out)

    h, w = dist_out.shape
    out = np.zeros((h, w, 3), dtype=np.float32)
    out = np.array(stroke_rgb, dtype=np.float32) * np.ones((h, w, 3), dtype=np.float32)
    out = out * (1.0 - a_black[..., None]) + np.array((6, 6, 8), dtype=np.float32) * a_black[..., None]
    out = out * (1.0 - a_white[..., None]) + np.array((252, 252, 254), dtype=np.float32) * a_white[..., None]
    out = out * (1.0 - alpha[..., None]) + arr[..., :3] * alpha[..., None]

    total_a = np.maximum(alpha, a_color)
    rgba = np.dstack([
        np.clip(out, 0, 255).astype(np.uint8),
        np.clip(total_a * 255.0, 0, 255).astype(np.uint8),
    ])
    return Image.fromarray(rgba, mode="RGBA")


def render_chrome_glyph(
    text: str,
    font_size: int,
    xy: Tuple[int, int],
    deep: Tuple[int, int, int],
    primary: Tuple[int, int, int],
    bright: Tuple[int, int, int],
    mode: str = "metallic",
    extra_shear: float = 0.0,
) -> Image.Image:
    """Render one ultra-crisp metallic chrome letter/word into a WORK_SIZE RGBA layer."""
    font = load_font(font_size)
    mask_img = Image.new("L", (WORK_SIZE, WORK_SIZE), 0)
    dr = ImageDraw.Draw(mask_img)
    dr.text(xy, text, font=font, fill=255)

    if abs(extra_shear) > 1e-4:
        mask_img = mask_img.transform(
            (WORK_SIZE, WORK_SIZE),
            Image.Transform.AFFINE,
            (1, extra_shear, -extra_shear * xy[1], 0, 1, 0),
            resample=Image.Resampling.BICUBIC,
        )

    alpha = np.array(mask_img).astype(np.float32) / 255.0
    m = alpha > 0.25
    ys, xs = np.where(m)
    if len(ys) == 0:
        return Image.new("RGBA", (WORK_SIZE, WORK_SIZE), (0, 0, 0, 0))

    y0, y1 = float(ys.min()), float(ys.max())
    x0, x1 = float(xs.min()), float(xs.max())
    dist_in = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
    # Bevel profile
    bevel_r = max(14.0, font_size * 0.042)
    b = np.clip(dist_in / bevel_r, 0.0, 1.0)
    gy, gx = np.gradient(b)

    yy, xx = np.mgrid[0:WORK_SIZE, 0:WORK_SIZE].astype(np.float32)
    ny_norm = np.clip((yy - y0) / max(1.0, y1 - y0), 0.0, 1.0)
    nx_norm = np.clip((xx - x0) / max(1.0, x1 - x0), 0.0, 1.0)

    if mode == "glossy_black":
        # Rich jet black with smooth diagonal chrome glint
        sheen = np.exp(-((ny_norm - 0.28 + nx_norm * 0.12) / 0.22) ** 2) * 0.26
        edge_glint = np.clip(-gy * 2.2 - gx * 1.4, 0.0, 1.0) * 0.42
        refl = np.clip(0.06 + sheen + edge_glint, 0.0, 1.0)
        rgb = chrome_palette_map(refl, (4, 4, 6), (22, 24, 30), (96, 100, 110), (235, 238, 245))
    elif mode == "silver":
        # Silky smooth brushed-silver diagonal chrome (NO harsh flat gray horizontal step!)
        curve = 0.54 + 0.34 * np.cos((ny_norm * 1.85 + nx_norm * 0.72 - 0.32) * math.pi)
        dark_band = -0.34 * np.exp(-((ny_norm - 0.54 + (nx_norm - 0.5) * 0.28) / 0.16) ** 2)
        bevel_hl = np.clip(-gy * 2.4 - gx * 1.4, -0.38, 0.48) * 0.34
        refl = np.clip(curve + dark_band + bevel_hl, 0.08, 0.98)
        rgb = chrome_palette_map(refl, (78, 80, 86), (162, 165, 174), (228, 230, 236), (255, 255, 255))
    else:
        # Vivid smooth metallic colorway chrome (Pink / Blue / Red / Silver) — rich saturated midtone!
        curve = 0.44 + 0.26 * np.cos((ny_norm * 1.55 + nx_norm * 0.55 - 0.25) * math.pi)
        deep_dip = -0.18 * np.exp(-((ny_norm - 0.60) / 0.18) ** 2)
        bevel_hl = np.clip(-gy * 2.4 - gx * 1.4, -0.30, 0.42) * 0.32
        refl = np.clip(curve + deep_dip + bevel_hl, 0.10, 0.80)
        rgb = chrome_palette_map(refl, deep, primary, bright, (255, 255, 255))

    # Crisp thin dark edge chisel right inside letter contour
    edge_dark = smoothstep(0.0, 0.22, 1.0 - b) * 0.0  # keep clean inner bevel
    out_rgb = rgb * (1.0 - edge_dark[..., None])

    rgba = np.dstack([
        np.clip(out_rgb, 0, 255).astype(np.uint8),
        np.clip(alpha * 255.0, 0, 255).astype(np.uint8),
    ])
    return Image.fromarray(rgba, mode="RGBA")


def build_fixed_I_My(cw: Dict) -> Image.Image:
    """Build exact fixed 'I' (brushed silver chrome) and 'My' (colorway 'M' + black 'y')
    with authentic triple Y2K sticker outlines matching seller_reference.jpg.
    """
    layer_fill = Image.new("RGBA", (WORK_SIZE, WORK_SIZE), (0, 0, 0, 0))

    # 'I' upper left: u ~ [0.05, 0.25], v ~ [0.08, 0.44]
    i_img = render_chrome_glyph(
        "I",
        font_size=790,
        xy=(140, 108),
        deep=cw["deep"],
        primary=cw["primary"],
        bright=cw["bright"],
        mode="silver",
        extra_shear=0.04,
    )
    # Give 'I' its own crisp inner white -> black -> color contour
    i_contoured = apply_sticker_contours(i_img, white_px=13.0, black_px=24.0, color_px=22.0, stroke_rgb=cw["stroke"])

    # 'M' lower left: u ~ [0.02, 0.25], v ~ [0.46, 0.65]
    m_img = render_chrome_glyph(
        "M",
        font_size=400,
        xy=(52, 875),
        deep=cw["deep"],
        primary=cw["primary"],
        bright=cw["bright"],
        mode="metallic",
        extra_shear=0.02,
    )
    # 'y' right next to 'M': slightly lower, glossy jet black
    y_img = render_chrome_glyph(
        "y",
        font_size=395,
        xy=(455, 895),
        deep=cw["deep"],
        primary=cw["primary"],
        bright=cw["bright"],
        mode="glossy_black",
        extra_shear=0.02,
    )
    my_fill = Image.alpha_composite(m_img, y_img)
    my_contoured = apply_sticker_contours(my_fill, white_px=13.0, black_px=22.0, color_px=20.0, stroke_rgb=cw["stroke"])

    layer_fill = Image.alpha_composite(layer_fill, my_contoured)
    layer_fill = Image.alpha_composite(layer_fill, i_contoured)
    return layer_fill


def draw_beveled_chrome_star(
    canvas: Image.Image,
    cx: float,
    cy: float,
    r_outer: float,
    r_inner: float,
    rot_deg: float,
    cw: Dict,
) -> Image.Image:
    """Draw a true 10-facet mathematically beveled 3D metallic chrome 5-point star."""
    pad = int(r_outer * 1.65)
    sz = pad * 2
    loc_x, loc_y = float(pad), float(pad)

    verts: List[Tuple[float, float]] = []
    for k in range(10):
        ang = math.radians(rot_deg - 90.0 + k * 36.0)
        rad = r_outer if (k % 2 == 0) else r_inner
        verts.append((loc_x + math.cos(ang) * rad, loc_y + math.sin(ang) * rad))

    star_img = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    dr = ImageDraw.Draw(star_img)

    # Alternate bright silver and dark steel chrome facets simulating overhead light
    light_dir = np.array([-0.55, -0.78])
    light_dir /= np.linalg.norm(light_dir)

    for k in range(10):
        p1 = verts[k]
        p2 = verts[(k + 1) % 10]
        # Outward facet normal in 2D projected
        mid = ((p1[0] + p2[0]) * 0.5 - loc_x, (p1[1] + p2[1]) * 0.5 - loc_y)
        mv = np.array(mid)
        mv /= (np.linalg.norm(mv) + 1e-6)
        dot = float(np.dot(mv, light_dir))

        if k % 2 == 0:
            # Left facet of each point (stronger metallic contrast)
            val = int(np.clip(218 + dot * 42, 145, 255))
            col = (val, val, min(255, val + 2), 255)
        else:
            # Right facet of each point (darker brushed steel)
            val = int(np.clip(95 + dot * 55, 38, 175))
            col = (val, val + 1, min(255, val + 4), 255)
        dr.polygon([(loc_x, loc_y), p1, p2], fill=col)

    # Subtle crisp central specular ridge lines
    for k in range(10):
        dr.line([(loc_x, loc_y), verts[k]], fill=(255, 255, 255, 190 if k % 2 == 0 else 110), width=max(1, int(r_outer * 0.018)))

    # Tight outer black + colorway sticker border around star
    star_contoured = apply_sticker_contours(
        star_img,
        white_px=max(4.0, r_outer * 0.04),
        black_px=max(8.0, r_outer * 0.085),
        color_px=max(9.0, r_outer * 0.095),
        stroke_rgb=cw["stroke"],
    )

    out = canvas.copy()
    out.alpha_composite(star_contoured, dest=(int(cx - pad), int(cy - pad)))
    return out


def build_stars_layer(cw: Dict) -> Image.Image:
    """Place the 5 beveled 3D chrome stars in the exact positions of seller_reference.jpg."""
    canvas = Image.new("RGBA", (WORK_SIZE, WORK_SIZE), (0, 0, 0, 0))
    # (u, v, outer_r_norm, inner_ratio, rot_deg)
    star_specs = [
        (0.285, 0.088, 0.060, 0.40, -18.0),   # Top-left peak of heart
        (0.892, 0.542, 0.060, 0.40, 18.0),    # Lower-right cluster upper
        (0.822, 0.620, 0.062, 0.40, -12.0),   # Lower-right cluster lower
        (0.145, 0.878, 0.056, 0.40, -15.0),   # Bottom-left corner under G
        (0.812, 0.888, 0.066, 0.40, 14.0),    # Bottom-right corner under nd
    ]
    for u, v, rn, ir, rot in star_specs:
        r_out = rn * WORK_SIZE
        canvas = draw_beveled_chrome_star(
            canvas,
            cx=u * WORK_SIZE,
            cy=v * WORK_SIZE,
            r_outer=r_out,
            r_inner=r_out * ir,
            rot_deg=rot,
            cw=cw,
        )
    return canvas


def draw_sparkle_flare(arr: np.ndarray, cx: float, cy: float, radius: float, intensity: float = 1.0) -> None:
    """Add crisp white Y2K 4-point star lens flare onto RGBA float array in-place."""
    h, w, _ = arr.shape
    span = int(radius * 1.45)
    x0, x1 = max(0, int(cx - span)), min(w, int(cx + span))
    y0, y1 = max(0, int(cy - span)), min(h, int(cy + span))
    if x1 <= x0 or y1 <= y0:
        return

    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dx = xx - cx
    dy = yy - cy
    d = np.sqrt(dx * dx + dy * dy) + 1e-6

    # Soft radiant glow core
    core = np.exp(-(d / (radius * 0.22)) ** 2) * 1.15
    halo = np.exp(-(d / (radius * 0.48)) ** 2) * 0.45

    # Sharp vertical & horizontal rays
    ray_h = np.exp(-(np.abs(dy) / (radius * 0.045)) ** 1.6) * np.exp(-(np.abs(dx) / (radius * 0.92)) ** 2.2)
    ray_v = np.exp(-(np.abs(dx) / (radius * 0.045)) ** 1.6) * np.exp(-(np.abs(dy) / (radius * 0.92)) ** 2.2)

    # Subtle smaller diagonal rays
    d1 = (dx + dy) * 0.7071
    d2 = (dx - dy) * 0.7071
    ray_d1 = np.exp(-(np.abs(d1) / (radius * 0.032)) ** 1.6) * np.exp(-(np.abs(d2) / (radius * 0.46)) ** 2.2) * 0.65
    ray_d2 = np.exp(-(np.abs(d2) / (radius * 0.032)) ** 1.6) * np.exp(-(np.abs(d1) / (radius * 0.46)) ** 2.2) * 0.65

    alpha_add = np.clip((core + halo + ray_h + ray_v + ray_d1 + ray_d2) * intensity, 0.0, 1.0)
    # STRAIGHT (un-premultiplied) pure white RGB so alpha_composite NEVER casts dark gray halos!
    patch = arr[y0:y1, x0:x1]
    patch[..., 0] = 1.0
    patch[..., 1] = 1.0
    patch[..., 2] = 1.0
    patch[..., 3] = np.clip(np.maximum(patch[..., 3], alpha_add), 0.0, 1.0)


def build_sparkles_layer() -> Image.Image:
    """Create crisp white 4-point lens flare sparkles matched to seller_reference.jpg."""
    arr = np.zeros((WORK_SIZE, WORK_SIZE, 4), dtype=np.float32)
    specs = [
        (0.452, 0.116, 0.092, 1.00),  # Left lobe peak flare
        (0.902, 0.190, 0.096, 1.00),  # Right shoulder flare
        (0.602, 0.632, 0.090, 1.00),  # Heart bottom tip flare
        (0.145, 0.878, 0.048, 0.92),  # Glint on bottom-left star
        (0.812, 0.888, 0.058, 0.95),  # Glint on bottom-right star
        (0.285, 0.088, 0.048, 0.90),  # Glint on top-left star
        (0.200, 0.125, 0.042, 0.85),  # Glint on 'I' top serif
    ]
    for u, v, rn, inten in specs:
        draw_sparkle_flare(arr, u * WORK_SIZE, v * WORK_SIZE, rn * WORK_SIZE, inten)
    return Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), mode="RGBA")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

    print("1/4 Building heart interior clipping mask + 4 tubular chrome rims...")
    heart_interior, heart_rims = build_heart_assets()
    place_on_canvas(heart_interior).save(OUT_DIR / "heart_interior_mask.png", dpi=(DPI, DPI))

    print("2/4 Building sparkle lens flares...")
    sparkles = build_sparkles_layer()
    place_on_canvas(sparkles).save(OUT_DIR / "sparkles_fx.png", dpi=(DPI, DPI))

    print("3/4 Building fixed I/My chrome text & beveled chrome stars for 4 colorways...")
    for cw in COLORWAYS:
        key = cw["key"]
        place_on_canvas(heart_rims[key]).save(OUT_DIR / f"heart_chrome_rim_{cw['id']}_{key}.png", dpi=(DPI, DPI))

        fixed_im = build_fixed_I_My(cw)
        place_on_canvas(fixed_im).save(OUT_DIR / f"fixed_I_My_{cw['id']}_{key}.png", dpi=(DPI, DPI))

        stars_im = build_stars_layer(cw)
        place_on_canvas(stars_im).save(OUT_DIR / f"stars_chrome_{cw['id']}_{key}.png", dpi=(DPI, DPI))
        print(f"   -> saved colorway {cw['id']}_{key} ({cw['label']})")

    # Build quick pre-Photoshop composite preview of colorway 1 (pink) just to check geometry visually
    print("4/4 Saving quick geometry sanity preview...")
    bg = Image.new("RGBA", (WORK_SIZE, WORK_SIZE), (255, 255, 255, 255))
    bg.alpha_composite(heart_interior)
    # Soft light-gray tint inside heart to visualize photo slot
    heart_hint = np.array(heart_interior).astype(np.float32)
    heart_hint[..., 0:3] = 242
    heart_hint[..., 3] *= 0.9
    bg.alpha_composite(Image.fromarray(heart_hint.astype(np.uint8), mode="RGBA"))
    bg.alpha_composite(heart_rims["pink"])
    bg.alpha_composite(build_fixed_I_My(COLORWAYS[0]))
    bg.alpha_composite(build_stars_layer(COLORWAYS[0]))
    bg.alpha_composite(sparkles)
    bg.convert("RGB").resize((900, 900), Image.Resampling.LANCZOS).save(PREVIEW_DIR / "_tmp_geom_check_pink.png")
    print("DONE. All 300 DPI modular assets written to:", OUT_DIR)


if __name__ == "__main__":
    main()
