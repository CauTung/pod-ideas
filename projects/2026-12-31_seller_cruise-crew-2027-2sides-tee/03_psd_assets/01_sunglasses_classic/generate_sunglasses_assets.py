"""Process Asset Mode raw PNGs into pixel-locked Light & Dark 300-DPI RGBA layers
for Concept 01 (Classic Retro Sunglasses + Rope Anchor + 3 Vertical Stripes) on 4500x5100 px canvas.

Zero AI calls. Strictly uses PIL.Image for all disk I/O (Unicode-safe on Windows).
OpenCV is used purely in RAM on numpy arrays for exterior floodfill and hull geometry.
"""
from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageDraw

ROOT = Path(r"D:\Tài Liệu\pod-ideas\projects\2026-12-31_seller_cruise-crew-2027-2sides-tee")
BASE = ROOT / "03_psd_assets" / "01_sunglasses_classic"
RAW_DIR = BASE / "raw"
ASSETS_DIR = BASE / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

INK_DARK = (20, 21, 24)      # #141518 charcoal-black for Light shirts
INK_LIGHT = (245, 243, 236)  # #F5F3EC warm bone-white for Dark shirts


def make_retro_stripes(w: int, h: int, colors_rgb: list[tuple[int, int, int]]) -> Image.Image:
    """Tightly packed 3 vertical retro stripes matching seller_ref.jpg dense spacing."""
    ss = 4
    sw, sh = w * ss, h * ss
    im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    stripe_w = int(round(w * 0.282)) * ss  # ~96px at w=340
    gap = int(round((w * ss - 3 * stripe_w) / 2.0))  # ~26px tight gap
    for i, col in enumerate(colors_rgb):
        x0 = i * (stripe_w + gap)
        x1 = x0 + stripe_w if i < 2 else sw
        d.rectangle([x0, 0, x1, sh], fill=(*col, 255))
    return im.resize((w, h), Image.Resampling.LANCZOS)


def process_cruise_crew_header() -> tuple[Image.Image, Image.Image]:
    """Extracts crisp RGBA 'CRUISE Crew' lockup from pure #FFFFFF background,
    returning pixel-locked (Light_tee_version, Dark_tee_version) at 2660x1440."""
    im = Image.open(RAW_DIR / "03_cruise_crew_header_raw.png").convert("RGB")
    arr = np.array(im)
    h, w, _ = arr.shape
    hsv = cv2.cvtColor(arr, cv2.COLOR_RGB2HSV)

    # Remove ONLY neutral near-white background (keeps all colorful CRUISE fills & black outlines solid!)
    is_white_bg = (np.min(arr, axis=2) > 226) & (hsv[:, :, 1] < 28)
    bg_mask = is_white_bg.astype(np.uint8) * 255

    # Soft anti-aliased edge transition around bg_mask
    bg_dil = cv2.dilate(bg_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)), iterations=1)
    edge_band = (bg_dil > 0) & (bg_mask == 0)
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]

    alpha = np.full((h, w), 255, dtype=np.uint8)
    alpha[bg_mask > 0] = 0
    edge_apply = edge_band & (lum > 140) & (hsv[:, :, 1] < 45)
    alpha[edge_apply] = np.clip((242.0 - lum[edge_apply]) * (255.0 / 160.0), 0, 255).astype(np.uint8)

    rgb_light = arr.copy()
    # Dark version: silky-smooth SOLID warm bone-white #F5F3EC on everything EXCEPT strong colorful CRUISE fills!
    rgb_dark = arr.copy()
    is_vivid_color = (hsv[:, :, 1] > 105) & (hsv[:, :, 2] > 115)
    # Keep vivid gold/teal/coral fills cleanly, erode 1px slightly only if needed — wait, keep vivid fills exact
    # and turn EVERY non-vivid opaque pixel (including all dark JPEG transition dust inside Crew & outlines!) bone-white!
    non_vivid = (~is_vivid_color) & (alpha > 0)
    rgb_dark[non_vivid, 0] = INK_LIGHT[0]
    rgb_dark[non_vivid, 1] = INK_LIGHT[1]
    rgb_dark[non_vivid, 2] = INK_LIGHT[2]

    # Also ensure Light version dark strokes are 100% crisp solid charcoal (zero dust)
    non_vivid_light = (~is_vivid_color) & (alpha > 0)
    rgb_light[non_vivid_light, 0] = INK_DARK[0]
    rgb_light[non_vivid_light, 1] = INK_DARK[1]
    rgb_light[non_vivid_light, 2] = INK_DARK[2]

    # Boost colorful CRUISE letters slightly on Dark for luminous punch
    ys, xs = np.where(alpha > 15)
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    l_crop = Image.fromarray(np.dstack([rgb_light[y0:y1, x0:x1], alpha[y0:y1, x0:x1]]), mode="RGBA")
    d_crop = Image.fromarray(np.dstack([rgb_dark[y0:y1, x0:x1], alpha[y0:y1, x0:x1]]), mode="RGBA")
    return fit_rgba_box(l_crop, 2660, 1440), fit_rgba_box(d_crop, 2660, 1440)


def process_anchor() -> tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
    im = Image.open(RAW_DIR / "01_anchor_rope_raw.png").convert("RGB")
    arr = np.array(im, dtype=np.float32)
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    # Crisp clean alpha from pure black-on-white silhouette
    alpha = np.clip((238.0 - lum) * (255.0 / 195.0), 0, 255).astype(np.uint8)
    ys, xs = np.where(alpha > 15)
    pad = 8
    x0, x1 = max(0, int(xs.min()) - pad), min(arr.shape[1], int(xs.max()) + pad)
    y0, y1 = max(0, int(ys.min()) - pad), min(arr.shape[0], int(ys.max()) + pad)
    crop_a = Image.fromarray(alpha[y0:y1, x0:x1], mode="L")

    def fit_on_box(tw: int, th: int, rgb: tuple[int, int, int]) -> Image.Image:
        cw, ch = crop_a.size
        sc = min(tw / cw, th / ch)
        nw, nh = int(round(cw * sc)), int(round(ch * sc))
        ra = crop_a.resize((nw, nh), Image.Resampling.LANCZOS)
        canvas = Image.new("RGBA", (tw, th), (*rgb, 0))
        paste_a = Image.new("L", (tw, th), 0)
        paste_a.paste(ra, ((tw - nw) // 2, (th - nh) // 2))
        canvas.putalpha(paste_a)
        return canvas

    b_light = fit_on_box(580, 740, INK_DARK)
    b_dark = fit_on_box(580, 740, INK_LIGHT)
    f_light = fit_on_box(940, 1120, INK_DARK)
    f_dark = fit_on_box(940, 1120, INK_LIGHT)
    return b_light, b_dark, f_light, f_dark


def remove_exterior_white(arr_rgb: np.ndarray) -> np.ndarray:
    """Removes ONLY exterior connected white background + interior enclosed pure-white
    gaps inside the steering wheel spokes & nose bridge, while keeping 100% of white
    cruise ship hulls & waves INSIDE the colorful sunset lenses opaque!"""
    h, w, _ = arr_rgb.shape
    near_white = (np.min(arr_rgb, axis=2) > 228).astype(np.uint8) * 255

    # Build lens interior mask FIRST using convex hulls of colorful pixels on left & right halves
    hsv = cv2.cvtColor(arr_rgb, cv2.COLOR_RGB2HSV)
    colorful = ((hsv[:, :, 1] > 48) & (hsv[:, :, 2] > 60)).astype(np.uint8) * 255
    lens_protect = np.zeros((h, w), dtype=np.uint8)
    mid_x = w // 2
    for sx0, sx1 in ((0, mid_x), (mid_x, w)):
        sub = colorful[:, sx0:sx1]
        ys, xs = np.where(sub > 0)
        if len(xs) > 100:
            pts = np.column_stack([xs + sx0, ys]).astype(np.int32)
            hull = cv2.convexHull(pts)
            cv2.fillConvexPoly(lens_protect, hull, 255)

    # Smooth interior alpha: remove any connected near-white region that is NOT protected inside lenses
    num, labels, stats, _ = cv2.connectedComponentsWithStats(near_white, connectivity=8)
    bg_mask = np.zeros((h, w), dtype=np.uint8)
    for lbl in range(1, num):
        comp = (labels == lbl)
        area = int(stats[lbl, cv2.CC_STAT_AREA])
        # Keep only if strongly inside lens_protect (ship hulls & wave foam!)
        inside_frac = float(np.sum(comp & (lens_protect > 0))) / float(max(1, area))
        if inside_frac < 0.85:
            bg_mask[comp] = 255

    # Soft anti-aliased transition strictly along outer border of bg_mask
    bg_dil = cv2.dilate(bg_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)), iterations=1)
    edge_band = (bg_dil > 0) & (bg_mask == 0)
    lum = 0.299 * arr_rgb[:, :, 0] + 0.587 * arr_rgb[:, :, 1] + 0.114 * arr_rgb[:, :, 2]
    alpha = np.full((h, w), 255, dtype=np.uint8)
    alpha[bg_mask > 0] = 0
    edge_a = np.clip((242.0 - lum) * (255.0 / 160.0), 0, 255).astype(np.uint8)
    # Only feather near-white edge pixels, keep dark rims solid
    edge_apply = edge_band & (lum > 145)
    alpha[edge_apply] = edge_a[edge_apply]
    return alpha, lens_protect


def recolor_frame_for_dark_tee(arr_rgb: np.ndarray, alpha: np.ndarray, lens_protect: np.ndarray) -> np.ndarray:
    """Recolors strictly the sunglasses outer frame, brow bar, nose bridge, temples,
    and ship's steering wheel to SOLID smooth warm bone-white #F5F3EC (zero speckles!),
    keeping dark palm trees & cruise ship hulls inside BOTH lenses sharp dark charcoal!"""
    out = arr_rgb.copy()
    hsv = cv2.cvtColor(arr_rgb, cv2.COLOR_RGB2HSV)

    # Start from all low-saturation non-transparent pixels (including JPEG edge dust)
    is_neutral = (hsv[:, :, 1] < 60) & (hsv[:, :, 2] < 225) & (alpha > 10)
    # Also include the actual bottom dark outer rim (which sits slightly inside the convex hull
    # below the lowest turquoise wave pixels!) by computing lens_inner from eroded colorful+wave area
    h, w = alpha.shape
    colorful_mask = ((hsv[:, :, 1] > 42) & (hsv[:, :, 2] > 55) & (alpha > 50)).astype(np.uint8) * 255
    # Fill holes inside each lens's colorful sky+wave contour rather than a loose convex hull
    lens_inner = np.zeros((h, w), dtype=np.uint8)
    mid_x = w // 2
    for sx0, sx1 in ((0, mid_x), (mid_x, w)):
        sub = colorful_mask[:, sx0:sx1]
        ys, xs = np.where(sub > 0)
        if len(xs) > 100:
            # Close horizontally/vertically across narrow black palms & ship hulls inside lens
            sub_cl = cv2.morphologyEx(sub, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
            cnts, _ = cv2.findContours(sub_cl, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if cnts:
                big = max(cnts, key=cv2.contourArea)
                cv2.drawContours(lens_inner[:, sx0:sx1], [big], -1, 255, thickness=-1)
    # Erode slightly so the black rim bordering the lens stays bone-white smoothly
    lens_inner = cv2.erode(lens_inner, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)), iterations=1)

    frame_mask = (is_neutral & (lens_inner == 0)).astype(np.uint8) * 255
    # Close tiny 1-2px JPEG speckle holes inside the frame & wheel
    frame_mask = cv2.morphologyEx(frame_mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    # Restrict strictly to alpha > 0 and outside lens_inner so lens interiors stay sharp
    fm_bool = (frame_mask > 0) & (alpha > 0) & (lens_inner == 0)

    out[fm_bool, 0] = INK_LIGHT[0]
    out[fm_bool, 1] = INK_LIGHT[1]
    out[fm_bool, 2] = INK_LIGHT[2]

    # Also ensure outer anti-aliased edge pixels along the bone-white frame are tinted bone-white
    # so zero gray/black fringe shows on black cotton shirts!
    outer_edge = (alpha > 0) & (alpha < 250) & (lens_inner == 0) & (hsv[:, :, 1] < 70)
    out[outer_edge, 0] = INK_LIGHT[0]
    out[outer_edge, 1] = INK_LIGHT[1]
    out[outer_edge, 2] = INK_LIGHT[2]
    return out


def remove_wheel_for_front_sunglasses(rgba: np.ndarray) -> np.ndarray:
    """Cleanly erases ONLY the lower centered ship's steering wheel below the nose bridge
    for the front chest pocket graphic."""
    out = rgba.copy()
    h, w, _ = out.shape
    alpha = out[:, :, 3]
    # Find the center gap between the two lower lenses (x around 38%..62%, y > 35%)
    cx = w // 2
    # Erase strictly inside the central wheel component by locating connected components after cutting thin bridge gap?
    # Simpler & razor-clean: inspect connected pixels inside the lower central zone below the nose bridge!
    # The wheel sits symmetrically centered horizontally (x in [0.36w..0.64w]) and strictly below y_bridge (y > 0.36h).
    # Keep pixels belonging to the two lenses (whose convex hulls sit left and right).
    rgb = out[:, :, :3]
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    colorful = ((hsv[:, :, 1] > 48) & (hsv[:, :, 2] > 60) & (alpha > 50)).astype(np.uint8) * 255

    lens_keep = np.zeros((h, w), dtype=np.uint8)
    for sx0, sx1 in ((0, cx), (cx, w)):
        sub = colorful[:, sx0:sx1]
        ys, xs = np.where(sub > 0)
        if len(xs) > 100:
            pts = np.column_stack([xs + sx0, ys]).astype(np.int32)
            hull = cv2.convexHull(pts)
            cv2.fillConvexPoly(lens_keep, hull, 255)
    # Dilate lens_keep generously so the full curved sunglass rims stay intact
    rim_keep = cv2.dilate(lens_keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (39, 39)), iterations=1)
    # Also keep upper brow bar & nose bridge (y < 0.35h)
    upper_keep = np.zeros((h, w), dtype=np.uint8)
    upper_keep[: int(h * 0.33), :] = 255
    keep_all = (rim_keep > 0) | (upper_keep > 0)

    # Erase wheel strictly in center band below nose bridge outside both dilated lens rims
    erase = (~keep_all) & (np.arange(h)[:, None] > int(h * 0.33)) & (np.abs(np.arange(w)[None, :] - cx) < int(w * 0.16))
    out[erase, 3] = 0
    return out


def fit_rgba_box(im: Image.Image, tw: int, th: int) -> Image.Image:
    a = np.array(im.split()[3])
    ys, xs = np.where(a > 12)
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    crop = im.crop((x0, y0, x1, y1))
    cw, ch = crop.size
    sc = min(tw / cw, th / ch)
    nw, nh = int(round(cw * sc)), int(round(ch * sc))
    resized = crop.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    canvas.paste(resized, ((tw - nw) // 2, (th - nh) // 2))
    return canvas


def main() -> None:
    # 1. Tight vertical retro stripes
    s_light = make_retro_stripes(340, 1460, [(232, 106, 66), (75, 192, 181), (244, 185, 66)])
    s_dark = make_retro_stripes(340, 1460, [(238, 117, 77), (89, 207, 196), (247, 196, 79)])
    s_light.save(ASSETS_DIR / "back_stripes_light.png")
    s_dark.save(ASSETS_DIR / "back_stripes_dark.png")

    # 2. Static 'CRUISE Crew' header lockup (pixel-locked Light & Dark!)
    cc_l, cc_d = process_cruise_crew_header()
    cc_l.save(ASSETS_DIR / "back_cruise_crew_light.png")
    cc_d.save(ASSETS_DIR / "back_cruise_crew_dark.png")

    # 3. Anchors
    ba_l, ba_d, fa_l, fa_d = process_anchor()
    ba_l.save(ASSETS_DIR / "back_anchor_light.png")
    ba_d.save(ASSETS_DIR / "back_anchor_dark.png")
    fa_l.save(ASSETS_DIR / "front_anchor_light.png")
    fa_d.save(ASSETS_DIR / "front_anchor_dark.png")

    # 4. Aviator sunglasses + ship's helm (full-width 2680x1260)
    sg_im = Image.open(RAW_DIR / "02_aviator_sunglasses_helm_raw.png").convert("RGB")
    sg_rgb = np.array(sg_im)
    alpha, lens_protect = remove_exterior_white(sg_rgb)

    rgba_light = np.dstack([sg_rgb, alpha])
    rgb_dark = recolor_frame_for_dark_tee(sg_rgb, alpha, lens_protect)
    rgba_dark = np.dstack([rgb_dark, alpha])

    ys, xs = np.where(alpha > 12)
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    sg_l_crop = Image.fromarray(rgba_light[y0:y1, x0:x1], mode="RGBA")
    sg_d_crop = Image.fromarray(rgba_dark[y0:y1, x0:x1], mode="RGBA")

    sg_l_back = fit_rgba_box(sg_l_crop, 2680, 1260)
    sg_d_back = fit_rgba_box(sg_d_crop, 2680, 1260)
    sg_l_back.save(ASSETS_DIR / "back_sunglasses_helm_light.png")
    sg_d_back.save(ASSETS_DIR / "back_sunglasses_helm_dark.png")

    # 5. Front sunglasses (wheel cleanly removed)
    fs_l_arr = remove_wheel_for_front_sunglasses(rgba_light[y0:y1, x0:x1])
    fs_d_arr = remove_wheel_for_front_sunglasses(rgba_dark[y0:y1, x0:x1])
    f_ys, f_xs = np.where(fs_l_arr[:, :, 3] > 12)
    fx0, fx1 = int(f_xs.min()), int(f_xs.max()) + 1
    fy0, fy1 = int(f_ys.min()), int(f_ys.max()) + 1
    fs_l = fit_rgba_box(Image.fromarray(fs_l_arr[fy0:fy1, fx0:fx1], mode="RGBA"), 940, 430)
    fs_d = fit_rgba_box(Image.fromarray(fs_d_arr[fy0:fy1, fx0:fx1], mode="RGBA"), 940, 430)
    fs_l.save(ASSETS_DIR / "front_sunglasses_light.png")
    fs_d.save(ASSETS_DIR / "front_sunglasses_dark.png")

    # 6. Visual asset check sheet (Light on white, Dark on matte black)
    sheet = Image.new("RGB", (2000, 1100), (247, 247, 245))
    dr = ImageDraw.Draw(sheet)
    dr.rectangle([1000, 0, 2000, 1100], fill=(22, 23, 26))

    for col, (st, ba, cc, sg, bg) in enumerate([
        (s_light, ba_l, cc_l, sg_l_back, (247, 247, 245)),
        (s_dark, ba_d, cc_d, sg_d_back, (22, 23, 26)),
    ]):
        ox = col * 1000
        comp = Image.new("RGBA", (920, 820), (*bg, 255))
        comp.alpha_composite(st.resize((85, 365), Image.Resampling.LANCZOS), dest=(50, 40))
        comp.alpha_composite(ba.resize((145, 185), Image.Resampling.LANCZOS), dest=(20, 130))
        comp.alpha_composite(cc.resize((665, 360), Image.Resampling.LANCZOS), dest=(190, 40))
        comp.alpha_composite(sg.resize((670, 315), Image.Resampling.LANCZOS), dest=(190, 415))
        sheet.paste(comp.convert("RGB"), (ox + 40, 140))

    sheet.save(BASE / "_scratch_assets_check.jpg", quality=90)

    print("Generated 12 assets in:", ASSETS_DIR)
    for f in sorted(ASSETS_DIR.glob("*.png")):
        im = Image.open(f)
        print(f"  {f.name:32s} {im.size} {im.mode} {f.stat().st_size:>9,} bytes")


if __name__ == "__main__":
    main()
