"""Generate 2000x2000 px Amazon/Etsy 'HOW TO CUSTOMIZE' listing guide infographic
for Vintage Cruise Social Club Tee (synced 1:1 from finalized master 7.psd).

Zero AI calls. Strictly uses PIL.Image + ImageDraw + ImageFont (arrow-free, Unicode-safe).
Output:
  - 03_psd_assets/previews/How_To_Customize.png
"""
import math
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent
PREVIEWS_DIR = BASE_DIR / "previews"
SRC_PREVIEW = PREVIEWS_DIR / "01_Ivory.jpg"
OUT_PNG = PREVIEWS_DIR / "How_To_Customize.png"

# Exact coastal palette (matches approved listing guide style)
BG_CREAM = (247, 245, 240)       # #F7F5F0 warm alabaster
CARD_WHITE = (255, 255, 255)
CARD_BORDER = (224, 219, 210)
NAVY = (24, 36, 56)              # #182438 deep coastal navy
CORAL = (232, 93, 59)            # #E85D3B high-visibility callout coral
TEAL = (46, 154, 146)            # #2E9A92 coastal teal accent
MUTED = (95, 102, 114)           # #5F6672 readable secondary text
WHITE = (255, 255, 255)
PILL_BG = (255, 247, 244)        # #FFF7F4 soft coral tint
PILL_BORDER = (242, 178, 160)
TEAL_BG = (241, 250, 249)        # #F1FAF9 soft teal tint
TEAL_BORDER = (165, 218, 213)
CHIP_BG = (250, 249, 246)

COLORWAYS = [
    ("#1", "Ivory",       "#F3EFE6", "#5B82B3"),
    ("#2", "Pepper",      "#3B3A3B", "#E8CDA4"),
    ("#3", "Moss",        "#4E5847", "#F4E8CC"),
    ("#4", "Chambray",    "#B8C7D6", "#2B4668"),
    ("#5", "Blossom",     "#E8C6C8", "#A8464C"),
    ("#6", "Blue Spruce", "#3B5756", "#F2D58C"),
    ("#7", "Mustard",     "#CFA24C", "#5A3820"),
    ("#8", "Berry",       "#6E3446", "#F6CFD3"),
    ("#9", "White",       "#F8F8F6", "#4F6B4C"),
]


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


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


def draw_dashed_rounded_rect(draw: ImageDraw.ImageDraw, box, radius, color, width=5, dash=16, gap=11):
    x0, y0, x1, y1 = [float(v) for v in box]
    r = float(min(radius, (x1 - x0) / 2.0, (y1 - y0) / 2.0))
    pts = []
    pts += [(x0 + r + (x1 - x0 - 2 * r) * t / 20.0, y0) for t in range(21)]
    for k in range(1, 13):
        a = -math.pi / 2 + (math.pi / 2) * (k / 12.0)
        pts.append((x1 - r + r * math.cos(a), y0 + r + r * math.sin(a)))
    pts += [(x1, y0 + r + (y1 - y0 - 2 * r) * t / 20.0) for t in range(1, 21)]
    for k in range(1, 13):
        a = (math.pi / 2) * (k / 12.0)
        pts.append((x1 - r + r * math.cos(a), y1 - r + r * math.sin(a)))
    pts += [(x1 - r - (x1 - x0 - 2 * r) * t / 20.0, y1) for t in range(1, 21)]
    for k in range(1, 13):
        a = math.pi / 2 + (math.pi / 2) * (k / 12.0)
        pts.append((x0 + r + r * math.cos(a), y1 - r + r * math.sin(a)))
    pts += [(x0, y1 - r - (y1 - y0 - 2 * r) * t / 20.0) for t in range(1, 21)]
    for k in range(1, 13):
        a = math.pi + (math.pi / 2) * (k / 12.0)
        pts.append((x0 + r + r * math.cos(a), y0 + r + r * math.sin(a)))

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


def draw_centered_text(draw, cx, y, text, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    w = bb[2] - bb[0]
    draw.text((cx - w / 2.0 - bb[0], y - bb[1]), text, font=font, fill=fill)


def draw_centered_xy(draw, cx, cy, text, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((cx - w / 2.0 - bb[0], cy - h / 2.0 - bb[1]), text, font=font, fill=fill)


def draw_box_badge(draw, cx, cy, num_str, r=23, fill=CORAL, halo=WHITE):
    draw.ellipse([cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4], fill=halo)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    draw_centered_xy(draw, cx, cy, num_str, F_BLACK(27), WHITE)


def draw_rounded_image(canvas: Image.Image, src: Image.Image, box, radius=22):
    x0, y0, x1, y1 = box
    tw, th = x1 - x0, y1 - y0
    resized = src.convert("RGBA").resize((tw, th), Image.Resampling.LANCZOS)
    ss = 4
    m = Image.new("L", (tw * ss, th * ss), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, tw * ss, th * ss], radius=radius * ss, fill=255)
    mask = m.resize((tw, th), Image.Resampling.LANCZOS)
    canvas.paste(resized, (x0, y0), mask)


def draw_callout_pill(draw, box, num_str, title, subtitle, is_teal=False):
    x0, y0, x1, y1 = box
    bg = TEAL_BG if is_teal else PILL_BG
    bdr = TEAL_BORDER if is_teal else PILL_BORDER
    acc = TEAL if is_teal else CORAL
    draw.rounded_rectangle(box, radius=20, fill=bg, outline=bdr, width=3)
    r = 28
    cx = x0 + 48
    cy = (y0 + y1) // 2
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=acc)
    draw_centered_xy(draw, cx, cy, num_str, F_BLACK(31), WHITE)

    tx = x0 + 96
    draw.text((tx, y0 + 22), title, font=F_BLACK(25), fill=NAVY)
    draw.text((tx, y0 + 58), subtitle, font=F_MED(21), fill=MUTED)


def main() -> None:
    if not SRC_PREVIEW.exists():
        raise FileNotFoundError(f"Missing preview source: {SRC_PREVIEW}")

    W, H = 2000, 2000
    canvas = Image.new("RGB", (W, H), BG_CREAM)
    draw = ImageDraw.Draw(canvas)

    # ---- HEADER (y = 34..216) ----
    draw_centered_text(draw, W // 2, 34, "HOW TO CUSTOMIZE", F_BLACK(84), NAVY)
    draw_centered_text(
        draw,
        W // 2,
        134,
        "1-SIDED FRONT PRINT   •   5 EASY PERSONALIZATION ZONES   •   9 VINTAGE COLORS",
        F_BOLD(26),
        CORAL,
    )
    # Coastal teal dividers + center coral dot
    div_y = 186
    draw.rounded_rectangle([420, div_y, 965, div_y + 7], radius=4, fill=TEAL)
    draw.rounded_rectangle([1035, div_y, 1580, div_y + 7], radius=4, fill=TEAL)
    draw.ellipse([991, div_y - 6, 1009, div_y + 12], fill=CORAL)

    # ---- LEFT ARTWORK CARD (x=52..1174, y=224..1744) ----
    lcard = (52, 224, 1174, 1744)
    draw.rounded_rectangle(lcard, radius=30, fill=CARD_WHITE, outline=CARD_BORDER, width=3)

    # Top pill header inside left card
    lpill_w, lpill_h = 620, 56
    lcx = (lcard[0] + lcard[2]) // 2
    draw.rounded_rectangle(
        [lcx - lpill_w // 2, 250, lcx + lpill_w // 2, 250 + lpill_h],
        radius=28,
        fill=NAVY,
    )
    draw_centered_xy(draw, lcx, 250 + lpill_h // 2, "FRONT PRINT  •  YOUR PERSONALIZATION ZONES", F_BOLD(23), WHITE)

    # Artwork image (exact 4500:5100 aspect ratio, zero cropping!)
    art_w = 1068
    art_h = int(round(art_w * 5100 / 4500))  # 1210 px
    art_x0 = lcx - art_w // 2
    art_y0 = 330
    art_box = (art_x0, art_y0, art_x0 + art_w, art_y0 + art_h)

    src_img = Image.open(SRC_PREVIEW)
    draw.rounded_rectangle(
        [art_box[0] - 2, art_box[1] - 2, art_box[2] + 2, art_box[3] + 2],
        radius=24,
        outline=(226, 220, 210),
        width=3,
    )
    draw_rounded_image(canvas, src_img, art_box, radius=22)

    # Helper to map 4500x5100 PSD coords -> left card image coords
    def mbox(px0, py0, px1, py1, pad=10):
        sx = art_w / 4500.0
        sy = art_h / 5100.0
        return (
            max(art_x0 + 6, art_x0 + px0 * sx - pad),
            max(art_y0 + 6, art_y0 + py0 * sy - pad),
            min(art_x0 + art_w - 6, art_x0 + px1 * sx + pad),
            min(art_y0 + art_h - 6, art_y0 + py1 * sy + pad),
        )

    # 5 exact dashed personalization zones (ZERO ARROWS!)
    b1 = mbox(500, 100, 3960, 995, pad=8)      # Custom Top Curved Text
    b2 = mbox(3675, 3425, 4345, 3675, pad=8)   # Custom Year
    b3 = mbox(865, 3705, 3620, 4535, pad=6)    # Custom Text (Script)
    b4 = mbox(685, 4600, 3800, 4855, pad=6)    # Custom Family Name
    b5 = mbox(1080, 4888, 3420, 5058, pad=2)   # Optional Bottom Text (hidden by default)

    # Soft translucent fill for optional zone 5 so buyers notice it cleanly
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rounded_rectangle(b5, radius=12, fill=(46, 154, 146, 32))
    canvas.paste(Image.alpha_composite(canvas.convert("RGBA"), ov).convert("RGB"))
    draw = ImageDraw.Draw(canvas)

    draw_dashed_rounded_rect(draw, b1, 18, CORAL, width=5, dash=16, gap=10)
    draw_dashed_rounded_rect(draw, b2, 14, CORAL, width=5, dash=12, gap=8)
    draw_dashed_rounded_rect(draw, b3, 18, CORAL, width=5, dash=16, gap=10)
    draw_dashed_rounded_rect(draw, b4, 12, CORAL, width=5, dash=14, gap=9)
    draw_dashed_rounded_rect(draw, b5, 11, TEAL, width=4, dash=12, gap=8)
    draw_centered_xy(draw, (b5[0] + b5[2]) / 2.0, (b5[1] + b5[3]) / 2.0, "OPTIONAL BOTTOM TEXT", F_BOLD(18), TEAL)

    draw_box_badge(draw, b1[0] + 6, b1[1] + 22, "1", r=23, fill=CORAL)
    draw_box_badge(draw, b2[2] - 24, b2[1] - 18, "2", r=23, fill=CORAL)
    draw_box_badge(draw, b3[0] + 4, b3[1] + 20, "3", r=23, fill=CORAL)
    draw_box_badge(draw, b4[0] - 66, (b4[1] + b4[3]) / 2.0, "4", r=22, fill=CORAL)
    draw_box_badge(draw, b5[0] - 26, (b5[1] + b5[3]) / 2.0, "5", r=21, fill=TEAL)

    # Bottom info strip inside left card
    note_box = (art_x0, 1574, art_x0 + art_w, 1706)
    draw.rounded_rectangle(note_box, radius=20, fill=(246, 244, 238), outline=(224, 219, 210), width=2)
    draw_centered_text(
        draw,
        lcx,
        1598,
        "SHIP, SUN, PALMS & \"EST.\" STAY PRINTED AS SHOWN",
        F_BLACK(24),
        NAVY,
    )
    draw_centered_text(
        draw,
        lcx,
        1642,
        "Light vintage screenprint patina on artwork • Crisp bold lettering for names & year",
        F_MED(21),
        MUTED,
    )

    # ---- RIGHT LEGEND & COLOR SWATCHES CARD (x=1200..1948, y=224..1744) ----
    rcard = (1200, 224, 1948, 1744)
    draw.rounded_rectangle(rcard, radius=30, fill=CARD_WHITE, outline=CARD_BORDER, width=3)
    rcx = (rcard[0] + rcard[2]) // 2

    rpill_w, rpill_h = 470, 56
    draw.rounded_rectangle(
        [rcx - rpill_w // 2, 250, rcx + rpill_w // 2, 250 + rpill_h],
        radius=28,
        fill=NAVY,
    )
    draw_centered_xy(draw, rcx, 250 + rpill_h // 2, "WHAT YOU CAN PERSONALIZE", F_BOLD(23), WHITE)

    pills = [
        ("1", "TOP CURVED TEXT",        "e.g. SAIL AWAY, CRUISE CREW", False),
        ("2", "YEAR (BESIDE SHIP)",     "e.g. 2027  (\"EST.\" stays printed)", False),
        ("3", "SCRIPT TEXT",            "e.g. Social Club, Girls Trip", False),
        ("4", "FAMILY / GROUP NAME",    "e.g. THE ANDERSON FAMILY", False),
        ("5", "BOTTOM TEXT (OPTIONAL)", "e.g. CARIBBEAN VOYAGE (or blank)", True),
    ]
    px0, px1 = rcard[0] + 32, rcard[2] - 32
    py = 336
    ph = 110
    pgap = 18
    for num, title, sub, is_teal in pills:
        draw_callout_pill(draw, (px0, py, px1, py + ph), num, title, sub, is_teal=is_teal)
        py += ph + pgap

    # Divider before 9 Vintage Colors
    div2_y = py + 28
    draw.line([(px0, div2_y), (px1, div2_y)], fill=(224, 219, 210), width=3)
    draw_centered_text(draw, rcx, div2_y + 28, "9 VINTAGE SHIRT & INK COLORS", F_BLACK(27), NAVY)
    draw_centered_text(draw, rcx, div2_y + 68, "Outer ring = Shirt color  •  Center dot = Print ink", F_MED(20), MUTED)

    # 3x3 swatch grid aligned flush with left card bottom strip
    gx0 = px0
    gy0 = div2_y + 114
    ggap_x = 16
    ggap_y = 20
    chip_w = (px1 - px0 - ggap_x * 2) // 3
    chip_h = 202

    for idx, (num_lbl, name, bg_hex, ink_hex) in enumerate(COLORWAYS):
        r_idx, c_idx = divmod(idx, 3)
        cx0 = gx0 + c_idx * (chip_w + ggap_x)
        cy0 = gy0 + r_idx * (chip_h + ggap_y)
        cx1, cy1 = cx0 + chip_w, cy0 + chip_h
        ccx = (cx0 + cx1) // 2

        draw.rounded_rectangle((cx0, cy0, cx1, cy1), radius=18, fill=CHIP_BG, outline=(222, 217, 208), width=2)

        # Nested garment circle + ink dot
        sc_y = cy0 + 70
        r_outer = 48
        r_inner = 22
        draw.ellipse(
            [ccx - r_outer, sc_y - r_outer, ccx + r_outer, sc_y + r_outer],
            fill=hex_to_rgb(bg_hex),
            outline=(192, 186, 176),
            width=2,
        )
        draw.ellipse(
            [ccx - r_inner, sc_y - r_inner, ccx + r_inner, sc_y + r_inner],
            fill=hex_to_rgb(ink_hex),
            outline=hex_to_rgb(bg_hex),
            width=2,
        )

        # Color number + name
        draw_centered_text(draw, ccx, cy0 + 132, f"{num_lbl} {name}", F_BLACK(21), NAVY)
        draw_centered_text(draw, ccx, cy0 + 162, f"Ink {ink_hex}", F_MED(17), MUTED)

    # ---- BOTTOM 3-STEP NAVY BAR (x=52..1948, y=1774..1944) ----
    bar = (52, 1774, 1948, 1944)
    draw.rounded_rectangle(bar, radius=28, fill=NAVY)
    steps = [
        ("STEP 1", CORAL, "Pick Shirt Color & Size"),
        ("STEP 2", TEAL,  "Click \"Customize Now\" & Fill 1–5"),
        ("STEP 3", CORAL, "Check Spelling & Add to Cart"),
    ]
    col_w = (bar[2] - bar[0]) / 3.0
    for i, (s_lbl, s_col, s_txt) in enumerate(steps):
        scx = bar[0] + col_w * (i + 0.5)
        if i > 0:
            dx = bar[0] + col_w * i
            draw.line([(dx, bar[1] + 34), (dx, bar[3] - 34)], fill=(58, 74, 102), width=3)
        spw, sph = 154, 42
        draw.rounded_rectangle(
            [scx - spw // 2, bar[1] + 30, scx + spw // 2, bar[1] + 30 + sph],
            radius=21,
            fill=s_col,
        )
        draw_centered_xy(draw, scx, bar[1] + 30 + sph // 2, s_lbl, F_BLACK(22), WHITE)
        draw_centered_text(draw, scx, bar[1] + 94, s_txt, F_SEMI(27), WHITE)

    canvas.save(OUT_PNG, format="PNG")
    print(f"[OK] Saved {OUT_PNG} ({canvas.size}, {OUT_PNG.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
