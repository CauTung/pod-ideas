"""Generate 2000x2000 px Amazon/Etsy 'HOW TO CUSTOMIZE' listing guide infographics
for BOTH Light Shirt and Dark Shirt editions of Cruise Crew 2027 (Concept 01).

Zero AI calls. Strictly uses PIL.Image + ImageDraw + ImageFont (Unicode-safe on Windows).
Outputs:
  - D:\\Con Quạ\\Mẫu 20\\How_To_Customize_Light.png
  - D:\\Con Quạ\\Mẫu 20\\How_To_Customize_Dark.png
  - 03_psd_assets\\01_sunglasses_classic\\previews\\how_to_customize_light.jpg
  - 03_psd_assets\\01_sunglasses_classic\\previews\\how_to_customize_dark.jpg
"""
import math
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"D:\Tài Liệu\pod-ideas\projects\2026-12-31_seller_cruise-crew-2027-2sides-tee")
CONCEPTS = ROOT / "02_concepts"
PREVIEWS = ROOT / "03_psd_assets" / "01_sunglasses_classic" / "previews"
PREVIEWS.mkdir(parents=True, exist_ok=True)
OUT_MAU20 = Path(r"D:\Con Quạ\Mẫu 20")

# Exact palette
BG_CREAM = (247, 245, 240)       # #F7F5F0 warm alabaster
CARD_WHITE = (255, 255, 255)
CARD_BORDER = (224, 219, 210)
NAVY = (24, 36, 56)              # #182438 deep coastal navy
CORAL = (232, 93, 59)            # #E85D3B high-visibility callout coral
TEAL = (46, 154, 146)            # #2E9A92 coastal teal accent
MUTED = (95, 102, 114)           # #5F6672 readable secondary text
WHITE = (255, 255, 255)
PILL_BG = (255, 247, 244)        # #FFF7F4 soft warm tint behind callouts
PILL_BORDER = (242, 178, 160)


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont:
    roots = [
        r"C:\Windows\Fonts",
        os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts"),
    ]
    for c in candidates:
        for r in roots:
            p = os.path.join(r, c)
            if os.path.isfile(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()


F_BLACK = lambda sz: load_font(["Montserrat-Black.ttf", "arialbd.ttf"], sz)
F_BOLD = lambda sz: load_font(["Montserrat-Bold.ttf", "arialbd.ttf"], sz)
F_SEMI = lambda sz: load_font(["Montserrat-SemiBold.ttf", "Montserrat-Bold.ttf", "arialbd.ttf"], sz)
F_MED = lambda sz: load_font(["Montserrat-Medium.ttf", "arial.ttf"], sz)


def draw_dashed_rounded_rect(draw: ImageDraw.ImageDraw, box, radius, color, width=6, dash=18, gap=12):
    x0, y0, x1, y1 = [float(v) for v in box]
    r = float(min(radius, (x1 - x0) / 2.0, (y1 - y0) / 2.0))
    # Build polyline around rounded rect perimeter
    pts = []
    # Top edge
    pts += [(x0 + r + (x1 - x0 - 2 * r) * t / 20.0, y0) for t in range(21)]
    # Top-right arc
    for k in range(1, 13):
        a = -math.pi / 2 + (math.pi / 2) * (k / 12.0)
        pts.append((x1 - r + r * math.cos(a), y0 + r + r * math.sin(a)))
    # Right edge
    pts += [(x1, y0 + r + (y1 - y0 - 2 * r) * t / 20.0) for t in range(1, 21)]
    # Bottom-right arc
    for k in range(1, 13):
        a = 0 + (math.pi / 2) * (k / 12.0)
        pts.append((x1 - r + r * math.cos(a), y1 - r + r * math.sin(a)))
    # Bottom edge
    pts += [(x1 - r - (x1 - x0 - 2 * r) * t / 20.0, y1) for t in range(1, 21)]
    # Bottom-left arc
    for k in range(1, 13):
        a = math.pi / 2 + (math.pi / 2) * (k / 12.0)
        pts.append((x0 + r + r * math.cos(a), y1 - r + r * math.sin(a)))
    # Left edge
    pts += [(x0, y1 - r - (y1 - y0 - 2 * r) * t / 20.0) for t in range(1, 21)]
    # Top-left arc
    for k in range(1, 13):
        a = math.pi + (math.pi / 2) * (k / 12.0)
        pts.append((x0 + r + r * math.cos(a), y0 + r + r * math.sin(a)))

    # Walk perimeter emitting dash segments
    dist = 0.0
    drawing = True
    seg = [pts[0]]
    cycle_len = dash
    for i in range(1, len(pts)):
        ax, ay = pts[i - 1]
        bx, by = pts[i]
        d = math.hypot(bx - ax, by - ay)
        if d == 0:
            continue
        pos = 0.0
        while pos < d:
            rem = cycle_len - dist
            step = min(rem, d - pos)
            t1 = (pos + step) / d
            px, py = ax + (bx - ax) * t1, ay + (by - ay) * t1
            if drawing:
                seg.append((px, py))
            dist += step
            pos += step
            if dist >= cycle_len - 1e-6:
                if drawing and len(seg) >= 2:
                    draw.line(seg, fill=color, width=width, joint="curve")
                drawing = not drawing
                cycle_len = dash if drawing else gap
                dist = 0.0
                seg = [(px, py)] if drawing else []
    if drawing and len(seg) >= 2:
        draw.line(seg, fill=color, width=width, joint="curve")


def draw_curved_arrow(draw: ImageDraw.ImageDraw, p0, p1, p2, color=CORAL, width=8, head_len=24, head_w=18, halo_color=None):
    pts = []
    for i in range(81):
        t = i / 80.0
        u = 1.0 - t
        x = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
        y = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
        pts.append((x, y))

    # Stop shaft slightly behind tip so arrowhead sits razor clean
    tip = pts[-1]
    prev = pts[-6]
    ang = math.atan2(tip[1] - prev[1], tip[0] - prev[0])
    ux, uy = math.cos(ang), math.sin(ang)
    px, py = -uy, ux
    back = (tip[0] - ux * (head_len * 0.72), tip[1] - uy * (head_len * 0.72))
    shaft_pts = pts[:-4] + [back]
    tri = [
        tip,
        (tip[0] - ux * head_len + px * (head_w * 0.55), tip[1] - uy * head_len + py * (head_w * 0.55)),
        (tip[0] - ux * head_len - px * (head_w * 0.55), tip[1] - uy * head_len - py * (head_w * 0.55)),
    ]

    if halo_color is not None:
        draw.line(shaft_pts, fill=halo_color, width=width + 6, joint="curve")
        r_dot = (width + 6) / 2.0
        draw.ellipse([p0[0] - r_dot, p0[1] - r_dot, p0[0] + r_dot, p0[1] + r_dot], fill=halo_color)
        htri = [
            (tip[0] + ux * 3, tip[1] + uy * 3),
            (tri[1][0] - ux * 2 + px * 3, tri[1][1] - uy * 2 + py * 3),
            (tri[2][0] - ux * 2 - px * 3, tri[2][1] - uy * 2 - py * 3),
        ]
        draw.polygon(htri, fill=halo_color)

    draw.line(shaft_pts, fill=color, width=width, joint="curve")
    r_s = width / 2.0
    draw.ellipse([p0[0] - r_s, p0[1] - r_s, p0[0] + r_s, p0[1] + r_s], fill=color)
    draw.polygon(tri, fill=color)


def paste_rounded_cover(base: Image.Image, src: Image.Image, box, radius=24):
    x0, y0, x1, y1 = box
    tw, th = x1 - x0, y1 - y0
    cw, ch = src.size
    sc = max(tw / cw, th / ch)
    nw, nh = int(round(cw * sc)), int(round(ch * sc))
    rs = src.resize((nw, nh), Image.Resampling.LANCZOS)
    ox = (nw - tw) // 2
    oy = (nh - th) // 2
    crop = rs.crop((ox, oy, ox + tw, oy + th)).convert("RGBA")

    # 4x AA rounded mask
    ss = 4
    m = Image.new("L", (tw * ss, th * ss), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, tw * ss, th * ss], radius=radius * ss, fill=255)
    mask = m.resize((tw, th), Image.Resampling.LANCZOS)
    base.paste(crop, (x0, y0), mask)
    return sc, ox, oy


def draw_centered_text(draw, cx, y, text, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    w = bb[2] - bb[0]
    draw.text((cx - w / 2.0 - bb[0], y - bb[1]), text, font=font, fill=fill)


def draw_callout_pill(draw: ImageDraw.ImageDraw, box, num_str: str, title: str, subtitle: str, accent=CORAL):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=22, fill=PILL_BG, outline=PILL_BORDER, width=3)
    # Number badge circle
    r = 31
    cx = x0 + 50
    cy = (y0 + y1) // 2
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=accent)
    fn_num = F_BLACK(36)
    bb = draw.textbbox((0, 0), num_str, font=fn_num)
    nw, nh = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((cx - nw / 2.0 - bb[0], cy - nh / 2.0 - bb[1]), num_str, font=fn_num, fill=WHITE)

    tx = x0 + 98
    ft = F_BLACK(31)
    # Auto-shrink subtitle slightly if needed so text never touches right pill border
    max_sub_w = (x1 - tx) - 22
    sub_sz = 22
    fs = F_MED(sub_sz)
    while sub_sz > 15 and draw.textbbox((0, 0), subtitle, font=fs)[2] > max_sub_w:
        sub_sz -= 1
        fs = F_MED(sub_sz)
    draw.text((tx, cy - 30), title, font=ft, fill=NAVY)
    draw.text((tx, cy + 10), subtitle, font=fs, fill=MUTED)


def map_src_box(src_box, img_box, sc, ox, oy):
    ix0, iy0, _, _ = img_box
    sx0, sy0, sx1, sy1 = src_box
    return (
        ix0 + sx0 * sc - ox,
        iy0 + sy0 * sc - oy,
        ix0 + sx1 * sc - ox,
        iy0 + sy1 * sc - oy,
    )


def build_guide(src_concept: Path, out_png: Path, out_jpg: Path, edition_label: str, is_dark: bool):
    W, H = 2000, 2000
    canvas = Image.new("RGBA", (W, H), (*BG_CREAM, 255))
    d = ImageDraw.Draw(canvas)

    # 1. Header
    draw_centered_text(d, W / 2, 42, "HOW TO CUSTOMIZE", F_BLACK(96), NAVY)
    draw_centered_text(d, W / 2, 152, f"2-SIDED PERSONALIZATION   •   {edition_label}", F_BOLD(31), CORAL)
    # Subtle thin divider ticks
    d.rounded_rectangle([W / 2 - 480, 204, W / 2 - 80, 210], radius=3, fill=TEAL)
    d.rounded_rectangle([W / 2 + 80, 204, W / 2 + 480, 210], radius=3, fill=TEAL)
    d.ellipse([W / 2 - 12, 195, W / 2 + 12, 219], fill=CORAL)

    # 2. Split source concept cleanly into Front panel (0..565) & Back panel (586..1152)
    full = Image.open(src_concept).convert("RGB")
    front_src = full.crop((0, 0, 565, 864))
    back_src = full.crop((586, 0, 1152, 864))

    # 3. Left & Right Cards
    left_card = (55, 240, 975, 1745)
    right_card = (1025, 240, 1945, 1745)
    for cb, badge_txt in [
        (left_card, "FRONT  •  LEFT CHEST"),
        (right_card, "BACK  •  FULL PRINT"),
    ]:
        d.rounded_rectangle(cb, radius=32, fill=CARD_WHITE, outline=CARD_BORDER, width=3)
        cx = (cb[0] + cb[2]) / 2.0
        pw = 440
        pill = (cx - pw / 2, cb[1] + 22, cx + pw / 2, cb[1] + 82)
        d.rounded_rectangle(pill, radius=30, fill=NAVY)
        draw_centered_text(d, cx, cb[1] + 35, badge_txt, F_BOLD(26), WHITE)

    # 4. Paste Front & Back photos cleanly (rounded)
    front_box = (85, 342, 945, 1448)
    back_box = (1055, 342, 1915, 1448)
    f_sc, f_ox, f_oy = paste_rounded_cover(canvas, front_src, front_box, radius=24)
    b_sc, b_ox, b_oy = paste_rounded_cover(canvas, back_src, back_box, radius=24)

    # Crisp subtle frame around photo windows
    d.rounded_rectangle(front_box, radius=24, outline=CARD_BORDER, width=3)
    d.rounded_rectangle(back_box, radius=24, outline=CARD_BORDER, width=3)

    # ---------------- FRONT CALLOUTS + MAGNIFIED ZOOM LOUPE ----------------
    # Pocket emblem highlight on model photo
    emblem_src = (380, 226, 514, 428)
    emb_box = map_src_box(emblem_src, front_box, f_sc, f_ox, f_oy)
    draw_dashed_rounded_rect(d, emb_box, radius=16, color=CORAL, width=5, dash=14, gap=10)

    # Magnified Zoom Loupe sitting cleanly over lower-left blank shirt zone (zero face/emblem collision!)
    loupe_crop_src = (368, 214, 526, 440)  # 158x226
    loupe_img = front_src.crop(loupe_crop_src)
    lw, lh = 340, 486  # ~2.15x crisp zoom!
    loupe_box = (118, 922, 118 + lw, 922 + lh)

    # Shadow behind zoom card
    d.rounded_rectangle((loupe_box[0] + 6, loupe_box[1] + 8, loupe_box[2] + 6, loupe_box[3] + 8), radius=24, fill=(20, 24, 32, 48))
    loupe_bg = (22, 23, 26) if is_dark else (255, 255, 255)
    d.rounded_rectangle(loupe_box, radius=24, fill=loupe_bg, outline=NAVY, width=6)
    paste_rounded_cover(canvas, loupe_img, (loupe_box[0] + 6, loupe_box[1] + 6, loupe_box[2] - 6, loupe_box[3] - 6), radius=20)
    d.rounded_rectangle(loupe_box, radius=24, outline=CORAL, width=5)

    # Tiny "ZOOM 2×" badge top-left of loupe
    zb = (loupe_box[0] + 14, loupe_box[1] - 24, loupe_box[0] + 168, loupe_box[1] + 22)
    d.rounded_rectangle(zb, radius=23, fill=CORAL)
    draw_centered_text(d, (zb[0] + zb[2]) / 2, zb[1] + 9, "ZOOM 2.2×", F_BOLD(21), WHITE)

    # Connector line from pocket dashed box -> top-right of zoom loupe
    d.line([(emb_box[0], emb_box[3] - 10), (loupe_box[2] - 10, loupe_box[1] + 12)], fill=CORAL, width=4)

    # Exact boxes INSIDE magnified zoom loupe for "2027" & "Name"
    def map_loupe_box(sx0, sy0, sx1, sy1):
        lx0, ly0, lx1, ly1 = loupe_box[0] + 6, loupe_box[1] + 6, loupe_box[2] - 6, loupe_box[3] - 6
        cw = loupe_crop_src[2] - loupe_crop_src[0]
        ch = loupe_crop_src[3] - loupe_crop_src[1]
        scx = (lx1 - lx0) / cw
        scy = (ly1 - ly0) / ch
        return (
            lx0 + (sx0 - loupe_crop_src[0]) * scx,
            ly0 + (sy0 - loupe_crop_src[1]) * scy,
            lx0 + (sx1 - loupe_crop_src[0]) * scx,
            ly0 + (sy1 - loupe_crop_src[1]) * scy,
        )

    fy_box = map_loupe_box(411, 308, 483, 349)   # Front "2027"
    fn_box = map_loupe_box(384, 360, 508, 424)   # Front "Name"
    draw_dashed_rounded_rect(d, fy_box, radius=10, color=CORAL, width=5, dash=12, gap=8)
    draw_dashed_rounded_rect(d, fn_box, radius=12, color=CORAL, width=5, dash=12, gap=8)

    # Front Callout Pills BELOW Front photo (y=1482..1716, clean side-by-side layout!)
    p1_box = (85, 1485, 503, 1712)
    p2_box = (527, 1485, 945, 1712)
    draw_callout_pill(d, p1_box, "1", "ENTER YEAR", "e.g. 2027 (Front)")
    draw_callout_pill(d, p2_box, "2", "ENTER NAME", "e.g. Sarah, Mom")

    # Crisp curved arrows from zoom loupe boxes -> Pill #1 (routing cleanly LEFT around "Name"!) & Pill #2
    draw_curved_arrow(
        d,
        (fy_box[0] - 6, (fy_box[1] + fy_box[3]) / 2.0),
        (90, 1280),
        ((p1_box[0] + p1_box[2]) / 2.0 - 40, p1_box[1] + 2),
        color=CORAL, width=7, head_len=24, head_w=19, halo_color=WHITE,
    )
    draw_curved_arrow(
        d,
        (fn_box[2] + 6, (fn_box[1] + fn_box[3]) / 2.0),
        (680, 1265),
        ((p2_box[0] + p2_box[2]) / 2.0, p2_box[1] + 2),
        color=CORAL, width=7, head_len=24, head_w=19, halo_color=WHITE,
    )

    # ---------------- BACK CALLOUTS (local coords inside back_src cropped at x=586!) ----------------
    by_src = (680 - 586, 392, 749 - 586, 756)    # Back vertical "2-0-2-7"
    bt_src = (751 - 586, 526, 1084 - 586, 758)   # Back 3-line "THIS WEEK WE DON'T GIVE A SHIP"
    by_box = map_src_box(by_src, back_box, b_sc, b_ox, b_oy)
    bt_box = map_src_box(bt_src, back_box, b_sc, b_ox, b_oy)

    draw_dashed_rounded_rect(d, by_box, radius=14, color=CORAL, width=6, dash=15, gap=10)
    draw_dashed_rounded_rect(d, bt_box, radius=16, color=CORAL, width=6, dash=16, gap=10)

    p3_box = (1055, 1485, 1425, 1712)
    p4_box = (1449, 1485, 1915, 1712)
    draw_callout_pill(d, p3_box, "3", "ENTER YEAR", "e.g. 2027 (Back)")
    draw_callout_pill(d, p4_box, "4", "CUSTOM TEXT", "e.g. WE DON'T GIVE A SHIP")

    draw_curved_arrow(
        d,
        ((by_box[0] + by_box[2]) / 2.0, by_box[3] + 6),
        (1240, 1410),
        ((p3_box[0] + p3_box[2]) / 2.0, p3_box[1] + 2),
        color=CORAL, width=7, head_len=24, head_w=19, halo_color=WHITE,
    )
    draw_curved_arrow(
        d,
        ((bt_box[0] + bt_box[2]) / 2.0, bt_box[3] + 6),
        (1650, 1410),
        ((p4_box[0] + p4_box[2]) / 2.0, p4_box[1] + 2),
        color=CORAL, width=7, head_len=24, head_w=19, halo_color=WHITE,
    )

    # 5. Bottom Conversion Step Bar
    bar = (55, 1785, 1945, 1945)
    d.rounded_rectangle(bar, radius=28, fill=NAVY)
    steps = [
        ("STEP 1", "Click \"Customize Now\""),
        ("STEP 2", "Enter Name, Year & Custom Text"),
        ("STEP 3", "Check Spelling & Add to Cart"),
    ]
    seg_w = (bar[2] - bar[0]) / 3.0
    for i, (st_lbl, st_txt) in enumerate(steps):
        sx = bar[0] + i * seg_w + seg_w / 2.0
        # Small coral dot pill
        sp = (sx - 82, bar[1] + 28, sx + 82, bar[1] + 72)
        d.rounded_rectangle(sp, radius=22, fill=CORAL if i != 1 else TEAL)
        draw_centered_text(d, sx, sp[1] + 9, st_lbl, F_BLACK(22), WHITE)
        draw_centered_text(d, sx, bar[1] + 92, st_txt, F_SEMI(26), WHITE)
        if i < 2:
            # Subtle vertical separator + tiny arrow
            vx = bar[0] + (i + 1) * seg_w
            d.line([(vx, bar[1] + 34), (vx, bar[3] - 34)], fill=(58, 76, 106), width=3)

    # Save lossless PNG to D:\Con Quạ\Mẫu 20\ AND lightweight JPEG q91 preview to repo
    rgb_out = canvas.convert("RGB")
    rgb_out.save(out_png, "PNG")
    rgb_out.save(out_jpg, "JPEG", quality=91)
    print(f"Saved: {out_png} ({out_png.stat().st_size:,} bytes)")
    print(f"Saved: {out_jpg} ({out_jpg.stat().st_size:,} bytes)")


def main() -> None:
    build_guide(
        CONCEPTS / "concept_01_polish_light.png",
        OUT_MAU20 / "How_To_Customize_Light.png",
        PREVIEWS / "how_to_customize_light.jpg",
        "LIGHT SHIRT (DARK INK)",
        is_dark=False,
    )
    build_guide(
        CONCEPTS / "concept_01_polish_dark.png",
        OUT_MAU20 / "How_To_Customize_Dark.png",
        PREVIEWS / "how_to_customize_dark.jpg",
        "DARK SHIRT (WHITE INK)",
        is_dark=True,
    )


if __name__ == "__main__":
    main()
