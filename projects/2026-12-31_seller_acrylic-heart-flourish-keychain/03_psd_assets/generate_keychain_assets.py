"""Generate 4x supersampled 300-DPI parametric RGBA assets for BOTH
approved Acrylic Wedding Photo Keychain designs on the factory template:
  D:\\Con Quạ\\1 layer - 1 side - Custom shaped Keychain (M) - FS (1).psd (1200x2400 @ 300 DPI)

Design 01 (1:1 Clone):     Polaroid Clear Acrylic + Swooping Heart Flourish ("Grace" / "Jason")
Design 02 (Safe Remix):    Arch-Window Boutique Clear Acrylic ("Grace & Jason" / hairline heart / "JUNE 14, 2026")

Strictly uses PIL.Image for all disk I/O (Unicode-safe on Windows).
OpenCV is used purely in RAM on numpy arrays for perspective rectification.
Zero AI calls.
"""
import math
from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(r"D:\Tài Liệu\pod-ideas\projects\2026-12-31_seller_acrylic-heart-flourish-keychain")
CONCEPTS_DIR = ROOT / "02_concepts"
ASSETS_DIR = ROOT / "03_psd_assets" / "assets"
PREVIEWS_DIR = ROOT / "03_psd_assets" / "previews"
OUT_DIR = ROOT / "04_psd_output"

for d in (
    ASSETS_DIR,
    PREVIEWS_DIR,
    OUT_DIR / "01_clone_polaroid_heart",
    OUT_DIR / "02_safe_remix_arch_editorial",
):
    d.mkdir(parents=True, exist_ok=True)

W, H = 1200, 2400
SS = 4  # 4x supersampling for razor-sharp smooth curves

# Factory geometry inside safe zones (top y=47..1152, bottom y=1247..2353)
CX = 600
BODY_X0, BODY_X1 = 272, 928       # width = 656 px
BODY_Y0, BODY_Y1 = 158, 1140      # height = 982 px (~2:3 Polaroid acrylic body)
BODY_R = 42                       # outer rounded corner radius
TAB_CY = 121                      # eyelet center Y (top half)
TAB_R_OUTER = 61                  # top edge at y=60 (safely inside y>=50)
TAB_R_INNER = 19                  # hole diameter 38px = 0.127 in >= 0.09 in; wall = 42px = 0.140 in (0.13-0.15 in)
DESIGN_DY = 1200

# Design 01: Polaroid rectangular photo window (shifted +1200)
D1_PX0, D1_PX1 = 322, 878         # width = 556 px (50px even side margin)
D1_PY0, D1_PY1 = 1408, 2034       # height = 626 px (50px top margin below body top 1358)
D1_PR = 8                         # subtle Polaroid print corner softness

# Design 02: Semicircular arch-top photo window (shifted +1200)
D2_PX0, D2_PX1 = 322, 878         # width = 556 px (R = 278 px semicircle)
D2_PY0, D2_PY1 = 1408, 2044       # height = 636 px (apex at 1408, arch springline at 1686, flat bottom at 2044)
D2_ARCH_R = (D2_PX1 - D2_PX0) // 2


def make_keychain_mask(dy: int, with_hole: bool = True) -> Image.Image:
    """Exact 4x supersampled keychain alpha mask (L mode, 1200x2400)."""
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

    # 1. Main rounded rectangle body
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=br, fill=255)

    # 2. Smooth tab bridge + concave shoulder fillets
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

    # 3. Outer circular eyelet cap
    draw.ellipse([cx - tr_out, tcy - tr_out, cx + tr_out, tcy + tr_out], fill=255)

    # 4. Inner hang hole
    if with_hole:
        draw.ellipse([cx - tr_in, tcy - tr_in, cx + tr_in, tcy + tr_in], fill=0)

    return mask.resize((W, H), Image.Resampling.LANCZOS)


def solid_rgba_from_mask(mask: Image.Image, rgb: tuple[int, int, int]) -> Image.Image:
    out = Image.new("RGBA", mask.size, (rgb[0], rgb[1], rgb[2], 0))
    out.putalpha(mask)
    return out


def make_clear_preview_rgba(mask: Image.Image) -> Image.Image:
    """Translucent frosted clear acrylic visual guide with fine 2px bevel rim (kept hidden in prod PSD)."""
    eroded = mask.filter(ImageFilter.MinFilter(5))
    arr_m = np.array(mask, dtype=np.int16)
    arr_e = np.array(eroded, dtype=np.int16)
    edge = np.clip(arr_m - arr_e, 0, 255)

    out = np.zeros((H, W, 4), dtype=np.uint8)
    fill_a = (arr_m * 0.22).astype(np.int16)
    rim_a = (edge * 0.72).astype(np.int16)
    final_a = np.clip(np.maximum(fill_a, rim_a), 0, 255).astype(np.uint8)

    is_rim = rim_a > fill_a
    # Subtle glass tint fill vs crisp bevel rim
    out[arr_m > 0, 0] = 228
    out[arr_m > 0, 1] = 232
    out[arr_m > 0, 2] = 238
    out[is_rim, 0] = 160
    out[is_rim, 1] = 168
    out[is_rim, 2] = 178
    out[:, :, 3] = final_a
    return Image.fromarray(out, mode="RGBA")


def make_polaroid_photo_mask() -> Image.Image:
    sw, sh = W * SS, H * SS
    m = Image.new("L", (sw, sh), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle(
        [D1_PX0 * SS, D1_PY0 * SS, D1_PX1 * SS, D1_PY1 * SS],
        radius=D1_PR * SS,
        fill=255,
    )
    return solid_rgba_from_mask(m.resize((W, H), Image.Resampling.LANCZOS), (128, 128, 128))


def make_arch_photo_mask() -> Image.Image:
    sw, sh = W * SS, H * SS
    m = Image.new("L", (sw, sh), 0)
    d = ImageDraw.Draw(m)
    x0, x1 = D2_PX0 * SS, D2_PX1 * SS
    y0, y1 = D2_PY0 * SS, D2_PY1 * SS
    r = D2_ARCH_R * SS
    spring_y = y0 + r
    # Semicircle upper dome + straight vertical sides down to flat bottom
    d.ellipse([x0, y0, x1, y0 + 2 * r], fill=255)
    d.rectangle([x0, spring_y, x1, y1], fill=255)
    return solid_rgba_from_mask(m.resize((W, H), Image.Resampling.LANCZOS), (128, 128, 128))


def sample_cubic_bezier(p0, p1, p2, p3, n=120):
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        u = 1.0 - t
        x = (u**3)*p0[0] + 3*(u**2)*t*p1[0] + 3*u*(t**2)*p2[0] + (t**3)*p3[0]
        y = (u**3)*p0[1] + 3*(u**2)*t*p1[1] + 3*u*(t**2)*p2[1] + (t**3)*p3[1]
        pts.append((x, y))
    return pts


def draw_variable_stroke(draw: ImageDraw.ImageDraw, pts, base_w_ss, taper_start=0.08, taper_end=0.08, min_frac=0.28):
    """Draws a smooth tapered monoline calligraphy stroke using overlapping filled disks."""
    total = len(pts)
    for i, (x, y) in enumerate(pts):
        f = i / float(max(1, total - 1))
        w = base_w_ss
        if f < taper_start:
            k = f / taper_start
            w = base_w_ss * (min_frac + (1.0 - min_frac) * math.sin(k * math.pi / 2.0))
        elif f > 1.0 - taper_end:
            k = (1.0 - f) / taper_end
            w = base_w_ss * (min_frac + (1.0 - min_frac) * math.sin(k * math.pi / 2.0))
        r = w / 2.0
        draw.ellipse([x - r, y - r, x + r, y + r], fill=255)


def make_heart_flourish_line() -> Image.Image:
    """Design 01: Continuous swooping monoline calligraphic line curving under 'Grace',
    looping cleanly upward into a small tilted open heart at dead center, and sweeping
    gracefully up-right above 'Jason' (matching Concept 01)."""
    sw, sh = W * SS, H * SS
    mask = Image.new("L", (sw, sh), 0)
    draw = ImageDraw.Draw(mask)

    # All coords in 1x canvas px, scaled by SS
    # Segment 1: swoop from left under "Grace" to crossing point below heart
    s1 = sample_cubic_bezier((346, 2248), (420, 2196), (512, 2218), (602, 2190), n=160)
    # Segment 2: loop upward into left lobe of tilted open heart
    s2 = sample_cubic_bezier((602, 2190), (632, 2166), (620, 2116), (596, 2138), n=120)
    # Segment 3: tiny dip at top center cleft of heart
    s3 = sample_cubic_bezier((596, 2138), (593, 2142), (590, 2146), (587, 2143), n=40)
    # Segment 4: curve out through right-to-left lobe back down through crossing point
    s4 = sample_cubic_bezier((587, 2143), (566, 2116), (546, 2162), (602, 2190), n=140)
    # Segment 5: wait — swap lobe orientation so heart leans gently slightly right like handwriting!
    # Actually let's build an exact tilted open calligraphy heart via smooth Béziers centered at (600, 2160):
    cross = (604, 2188)   # heart tip / line crossing
    seg_left = sample_cubic_bezier((344, 2262), (430, 2184), (522, 2224), cross, n=180)
    # Heart loop tilted ~12 deg gently right, clean open silhouette
    seg_h1 = sample_cubic_bezier(cross, (548, 2166), (558, 2110), (596, 2135), n=130)
    seg_h2 = sample_cubic_bezier((596, 2135), (624, 2102), (664, 2134), cross, n=130)
    # Exit flourish sweeping gracefully right with a gentle S-lift above "Jason"
    seg_right = sample_cubic_bezier(cross, (680, 2124), (796, 2148), (866, 2078), n=180)

    pts = [(x * SS, y * SS) for (x, y) in (seg_left + seg_h1[1:] + seg_h2[1:] + seg_right[1:])]
    draw_variable_stroke(draw, pts, base_w_ss=7.2 * SS, taper_start=0.10, taper_end=0.12, min_frac=0.30)

    return solid_rgba_from_mask(mask.resize((W, H), Image.Resampling.LANCZOS), (26, 26, 29))


def make_divider_heart_rule() -> Image.Image:
    """Design 02: Whisper-thin horizontal hairline divider with a tiny neat open center heart."""
    sw, sh = W * SS, H * SS
    mask = Image.new("L", (sw, sh), 0)
    draw = ImageDraw.Draw(mask)

    cy = 2196
    line_h = 4.2 * SS
    # Left horizontal hairline (x=342..564)
    draw.rounded_rectangle(
        [342 * SS, cy * SS - line_h / 2, 564 * SS, cy * SS + line_h / 2],
        radius=line_h / 2,
        fill=255,
    )
    # Right horizontal hairline (x=636..858)
    draw.rounded_rectangle(
        [636 * SS, cy * SS - line_h / 2, 858 * SS, cy * SS + line_h / 2],
        radius=line_h / 2,
        fill=255,
    )
    # Centered crisp open monoline heart (~38x34 px centered at (600, 2196))
    bot = (600, 2213)
    cleft = (600, 2187)
    left_arc = sample_cubic_bezier(bot, (574, 2198), (576, 2170), cleft, n=100)
    right_arc = sample_cubic_bezier(cleft, (624, 2170), (626, 2198), bot, n=100)
    pts = [(x * SS, y * SS) for (x, y) in (left_arc + right_arc[1:])]
    draw_variable_stroke(draw, pts, base_w_ss=4.6 * SS, taper_start=0.0, taper_end=0.0, min_frac=1.0)

    return solid_rgba_from_mask(mask.resize((W, H), Image.Resampling.LANCZOS), (25, 25, 29))


def inset_quad(quad: np.ndarray, inset_px: float) -> np.ndarray:
    """Pulls each corner inward toward the quad center slightly to avoid border edge bleed."""
    center = quad.mean(axis=0)
    out = []
    for p in quad:
        v = p - center
        norm = np.linalg.norm(v)
        out.append(p - v * (inset_px / norm))
    return np.array(out, dtype=np.float32)


def warp_photo_to_canvas(src_path: Path, quad_tl_tr_br_bl: np.ndarray, dst_box: tuple[int, int, int, int], bleed: int = 16) -> Image.Image:
    """Rectifies a tilted photo region cleanly into an upright RGBA layer on the 1200x2400 canvas."""
    im = Image.open(src_path).convert("RGB")
    arr = np.array(im)

    tx0, ty0, tx1, ty1 = dst_box
    tw = (tx1 - tx0) + 2 * bleed
    th = (ty1 - ty0) + 2 * bleed

    # Measure natural upright aspect from quad edges
    w_top = np.linalg.norm(quad_tl_tr_br_bl[1] - quad_tl_tr_br_bl[0])
    w_bot = np.linalg.norm(quad_tl_tr_br_bl[2] - quad_tl_tr_br_bl[3])
    h_lft = np.linalg.norm(quad_tl_tr_br_bl[3] - quad_tl_tr_br_bl[0])
    h_rgt = np.linalg.norm(quad_tl_tr_br_bl[2] - quad_tl_tr_br_bl[1])
    qw = max(w_top, w_bot)
    qh = max(h_lft, h_rgt)

    dst_quad = np.array([[0, 0], [qw, 0], [qw, qh], [0, qh]], dtype=np.float32)
    M = cv2.getPerspectiveTransform(quad_tl_tr_br_bl, dst_quad)
    warped = cv2.warpPerspective(arr, M, (int(round(qw)), int(round(qh))), flags=cv2.INTER_CUBIC)

    wpil = Image.fromarray(warped, mode="RGB")
    # Cover-resize into target box + bleed
    cw, ch = wpil.size
    scale = max(tw / cw, th / ch)
    resized = wpil.resize((int(round(cw * scale)), int(round(ch * scale))), Image.Resampling.LANCZOS)
    rw, rh = resized.size
    ox = (rw - tw) // 2
    oy = max(0, int((rh - th) * 0.30))  # bias slightly upward to protect heads/faces
    fitted = resized.crop((ox, oy, ox + tw, oy + th)).convert("RGBA")

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.paste(fitted, (tx0 - bleed, ty0 - bleed))
    return canvas


def main() -> None:
    cut_mask = make_keychain_mask(dy=0, with_hole=True)
    design_mask = make_keychain_mask(dy=DESIGN_DY, with_hole=True)

    # Shared factory cut & clear body guide
    solid_rgba_from_mask(cut_mask, (0, 0, 0)).save(ASSETS_DIR / "file_cut_solid_black.png")
    make_clear_preview_rgba(design_mask).save(ASSETS_DIR / "body_clear_preview.png")

    # Combined binary diecut mask (255 inside top FILE CUT or bottom FILE DESIGN, 0 outside)
    comb = np.maximum(np.array(cut_mask), np.array(design_mask))
    comb_bin = Image.fromarray(((comb > 0).astype(np.uint8) * 255), mode="L")
    comb_bin.save(ASSETS_DIR / "combined_diecut_mask.png")

    # Design 01: Polaroid mask + upright photo + heart flourish
    p1_mask = make_polaroid_photo_mask()
    p1_mask.save(ASSETS_DIR / "photo_1_polaroid_mask.png")
    q1 = inset_quad(
        np.array([[161.9, 425.5], [476.5, 280.0], [644.4, 642.9], [329.8, 788.4]], dtype=np.float32),
        inset_px=6.5,
    )
    sp1 = warp_photo_to_canvas(CONCEPTS_DIR / "concept_01_clone.png", q1, (D1_PX0, D1_PY0, D1_PX1, D1_PY1), bleed=16)
    sp1.save(ASSETS_DIR / "sample_photo_01.png")
    hf = make_heart_flourish_line()
    hf.save(ASSETS_DIR / "heart_flourish_line.png")

    # Design 02: Arch mask + upright photo + hairline heart divider
    p2_mask = make_arch_photo_mask()
    p2_mask.save(ASSETS_DIR / "photo_2_arch_mask.png")
    # Build exact rotated rectangle aligned with arch edges at angle -13.21 deg,
    # keeping bottom strictly at the flat bottom edge of the photo (above "Grace & Jason")
    tl = np.array([223.5, 461.4], dtype=np.float32)
    tr = np.array([568.0, 380.6], dtype=np.float32)
    # Unit downward vector perpendicular to top edge
    v_top = tr - tl
    u_x = v_top / np.linalg.norm(v_top)
    u_y = np.array([-u_x[1], u_x[0]], dtype=np.float32)  # points down-right
    # Height of arch photo from top apex (y_top) down to straight bottom edge (measured visually ~380px)
    h_arch_photo = 376.0
    bl = tl + u_y * h_arch_photo
    br = tr + u_y * h_arch_photo
    # Pull inward slightly on left/right/bottom so zero stone or white acrylic edge leaks into arch interior
    tl_in = tl + u_x * 13.0 + u_y * 4.0
    tr_in = tr - u_x * 16.0 + u_y * 4.0
    bl_in = bl + u_x * 13.0 - u_y * 6.0
    br_in = br - u_x * 16.0 - u_y * 6.0
    q2 = np.array([tl_in, tr_in, br_in, bl_in], dtype=np.float32)
    sp2 = warp_photo_to_canvas(CONCEPTS_DIR / "concept_02_safe_remix.png", q2, (D2_PX0, D2_PY0, D2_PX1, D2_PY1), bleed=16)
    sp2.save(ASSETS_DIR / "sample_photo_02.png")
    dv = make_divider_heart_rule()
    dv.save(ASSETS_DIR / "divider_heart_rule.png")

    # Quick visual asset check sheet (composite bottom halves side-by-side over pale stone)
    check = Image.new("RGB", (1400, 1080), (235, 232, 226))
    for i, (pm, sp, art) in enumerate([
        (p1_mask, sp1, hf),
        (p2_mask, sp2, dv),
    ]):
        tile = Image.new("RGBA", (W, H), (235, 232, 226, 255))
        tile.alpha_composite(Image.open(ASSETS_DIR / "body_clear_preview.png"))
        # Mask sample photo cleanly using pm alpha
        pm_a = pm.split()[3]
        masked_sp = sp.copy()
        masked_sp.putalpha(pm_a)
        tile.alpha_composite(masked_sp)
        tile.alpha_composite(art)
        crop_bot = tile.crop((240, 1240, 960, 2360)).convert("RGB")
        # Resize to fit 660px wide panel
        ratio = 660 / crop_bot.width
        panel = crop_bot.resize((660, int(round(crop_bot.height * ratio))), Image.Resampling.LANCZOS)
        check.paste(panel, (28 + i * 684, 26))
    check.save(ROOT / "03_psd_assets" / "_scratch_assets_check.jpg", quality=90)

    print("Generated all assets in:", ASSETS_DIR)
    for f in sorted(ASSETS_DIR.glob("*.png")):
        im = Image.open(f)
        print(f"  {f.name:28s} {im.size} {im.mode} {f.stat().st_size:>9,} bytes")


if __name__ == "__main__":
    main()
