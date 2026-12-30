"""Render a 4x3 visual comparison sheet showing 4 NEW data-driven Font Cases
(Trường hợp 4–7, 12 real keychain previews) mined from:
  - 5,066 real orders in output/received_orders_dump.jsonl
  - 15 top similar Google Drive PSDs (WT-53090925HVT, CAR_6666888825DMH, CAR-0411140426DVN...)
  - 213 existing PSDs in D:\\Con Quạ
DOES NOT modify any PSD files.
"""
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"D:\Tài Liệu\pod-ideas\projects\2026-12-30_seller_acrylic-photo-keychain")
ASSETS = ROOT / "03_psd_assets" / "assets"
OUT_PATH = ROOT / "03_psd_assets" / "previews" / "FONT_4_DATA_DRIVEN_CASES.jpg"

FONT_DIRS = [
    Path(r"C:\Windows\Fonts"),
    Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "Windows" / "Fonts",
]


def build_font_index() -> dict[str, Path]:
    idx: dict[str, Path] = {}
    for d in FONT_DIRS:
        if d.exists():
            for p in d.iterdir():
                if p.suffix.lower() in (".ttf", ".otf"):
                    idx.setdefault(p.name.lower(), p)
    return idx


def find_font_with_fallback(idx: dict[str, Path], options: list[tuple[str, str]]) -> tuple[str, Path]:
    """Each option is (display_name, exact_or_substring_filename). Returns (display_name, Path)."""
    for disp, pattern in options:
        pl = pattern.lower()
        if pl in idx:
            return disp, idx[pl]
        # Substring fallback when marked with '*'
        if "*" in pl:
            sub = pl.replace("*", "")
            for k, v in sorted(idx.items()):
                if sub in k:
                    return disp, v
    raise FileNotFoundError(f"No font found for options: {options}")


def check_text_coverage(font_path: Path, text: str) -> bool:
    try:
        from fontTools.ttLib import TTFont
        tt = TTFont(str(font_path))
        cmap = tt.getBestCmap() or {}
        for ch in text:
            if ord(ch) not in cmap:
                return False
        return True
    except Exception:
        return True


def build_base_keychain_tile() -> Image.Image:
    body = Image.open(ASSETS / "body_black.png").convert("RGBA")
    mask = Image.open(ASSETS / "photo_1_mask.png").convert("RGBA").split()[3]
    photo = Image.open(ASSETS / "sample_couple_photo.png").convert("RGBA")
    dash = Image.open(ASSETS / "divider_dash_white.png").convert("RGBA")

    comp = Image.new("RGBA", body.size, (0, 0, 0, 0))
    comp.alpha_composite(body)
    clipped = Image.new("RGBA", body.size, (0, 0, 0, 0))
    clipped.paste(photo, (0, 0), mask=mask)
    comp.alpha_composite(clipped)
    comp.alpha_composite(dash)
    return comp.crop((220, 1230, 980, 2370))


def draw_tracked_centered(draw: ImageDraw.ImageDraw, cx: int, cy: int, text: str, font: ImageFont.FreeTypeFont, color: tuple, tracking: int = 0) -> None:
    advances = []
    for ch in text:
        try:
            advances.append(font.getlength(ch))
        except Exception:
            b = draw.textbbox((0, 0), ch, font=font)
            advances.append(b[2] - b[0])
    total_w = sum(advances) + tracking * max(0, len(text) - 1)
    full_b = draw.textbbox((0, 0), text, font=font)
    th = full_b[3] - full_b[1]
    y = cy - th / 2 - full_b[1]
    x = cx - total_w / 2
    for ch, adv in zip(text, advances):
        draw.text((x, y), ch, font=font, fill=color)
        x += adv + tracking


def fit_font_to_width(font_path: Path, text: str, start_size: int, max_width: int, max_height: int) -> ImageFont.FreeTypeFont:
    sz = start_size
    tmp = Image.new("RGBA", (10, 10))
    td = ImageDraw.Draw(tmp)
    while sz >= 20:
        f = ImageFont.truetype(str(font_path), sz)
        b = td.textbbox((0, 0), text, font=f)
        w = b[2] - b[0]
        h = b[3] - b[1]
        if w <= max_width and h <= max_height:
            return f
        sz -= 2
    return ImageFont.truetype(str(font_path), 20)


def main() -> None:
    idx = build_font_index()
    _, ui_bold_p = find_font_with_fallback(idx, [("SegoeUISB", "seguisb.ttf"), ("ArialBold", "arialbd.ttf")])
    _, ui_reg_p = find_font_with_fallback(idx, [("SegoeUI", "segoeui.ttf"), ("Arial", "arial.ttf")])
    _, sub_p = find_font_with_fallback(idx, [("Montserrat", "Montserrat-Medium.ttf"), ("CenturyGothic", "GOTHIC.TTF"), ("SegoeUI", "segoeui.ttf")])

    CASES = [
        {
            "title": "TRƯỜNG HỢP 4 — REAL AMAZON ORDER BESTSELLERS  (Top font khách chọn nhiều nhất trong 5,066 đơn thật)",
            "accent": (245, 178, 72),
            "fonts": [
                {
                    "slot": "Font 1",
                    "options": [("Abril Fatface", "AbrilFatface-Regular.otf"), ("UVF Abril Fatface", "UVF AbrilFatface Regular.ttf")],
                    "note": "25× đơn thật · Serif thanh đậm tạp chí",
                    "text": "I'm yours, always",
                    "size": 52,
                    "max_h": 74,
                },
                {
                    "slot": "Font 2",
                    "options": [("Alexandra", "Alexandra Personal Use.ttf")],
                    "note": "21× đơn thật · Calligraphy viết tay bay bổng",
                    "text": "I'm yours, always",
                    "size": 76,
                    "max_h": 92,
                },
                {
                    "slot": "Font 3",
                    "options": [("Baloo 2 Bold", "Baloo2-Bold.ttf")],
                    "note": "Thay Comicbon (thiếu dấu ' ,) · Bo tròn dễ thương",
                    "text": "I'm yours, always",
                    "size": 54,
                    "max_h": 76,
                },
            ],
        },
        {
            "title": "TRƯỜNG HỢP 5 — DRIVE ACRYLIC / CAR-VISOR PROVEN  (CAR_6666888825DMH 58 đơn · CAR-0411140426DVN)",
            "accent": (96, 196, 232),
            "fonts": [
                {
                    "slot": "Font 1",
                    "options": [("Ameyallinda Signature", "Ameyallinda Signature.otf"), ("Authentic Signature", "Authentic Signature.otf")],
                    "note": "Drive CAR_6666888825DMH · Chữ ký mảnh",
                    "text": "I'm yours, always",
                    "size": 70,
                    "max_h": 92,
                },
                {
                    "slot": "Font 2",
                    "options": [("Alfa Slab One", "AlfaSlabOne-Regular.ttf")],
                    "note": "11× đơn thật · Slab-serif chân vuông đậm",
                    "text": "I'm yours, always",
                    "size": 46,
                    "max_h": 68,
                },
                {
                    "slot": "Font 3",
                    "options": [("SadGirls", "*sadgirl*"), ("BlackJack", "*blackjack*"), ("Oswald Light", "Oswald-Light.ttf"), ("Kenilla", "Kenilla.otf")],
                    "note": "Drive CAR-0411140426DVN · Nét thanh gọn",
                    "text": "I'M YOURS, ALWAYS",
                    "size": 58,
                    "max_h": 76,
                },
            ],
        },
        {
            "title": "TRƯỜNG HỢP 6 — HIGH-VOLUME HAPI WINNERS  (WT-53090925HVT 260 đơn & kho D:\\Con Quạ)",
            "accent": (122, 214, 152),
            "fonts": [
                {
                    "slot": "Font 1",
                    "options": [("Morl Rounded Bold", "morl-rounded-bold.ttf")],
                    "note": "36× PSD D:\\Con Quạ · Sans tròn siêu nét",
                    "text": "I'm yours, always",
                    "size": 48,
                    "max_h": 70,
                },
                {
                    "slot": "Font 2",
                    "options": [("Angelta Script", "Angelta Script.otf"), ("Aston Script", "Aston Script.ttf")],
                    "note": "Drive WT-53090925HVT (260 đơn) · Script mềm",
                    "text": "I'm yours, always",
                    "size": 72,
                    "max_h": 92,
                },
                {
                    "slot": "Font 3",
                    "options": [("Bauer Bodoni", "Bauer Bodoni Regular.otf"), ("Baskerville", "Baskerville-Regular Regular.otf")],
                    "note": "Serif cổ điển thanh lịch, đối lập mạnh",
                    "text": "I'M YOURS, ALWAYS",
                    "size": 42,
                    "max_h": 62,
                },
            ],
        },
        {
            "title": "TRƯỜNG HỢP 7 — COZY HANDCRAFTED & RETRO CHARM  (Đậm chất quà thủ công ấm áp từ kho thật)",
            "accent": (236, 128, 158),
            "fonts": [
                {
                    "slot": "Font 1",
                    "options": [("Almond Nougat", "Almond Nougat.otf"), ("Chunky Rosie", "ChunkyRosieDemo.otf")],
                    "note": "20× PSD D:\\Con Quạ · Tròn béo dễ thương",
                    "text": "I'm yours, always",
                    "size": 52,
                    "max_h": 76,
                },
                {
                    "slot": "Font 2",
                    "options": [("Sacramento", "Sacramento-Regular.ttf"), ("Sussan Script", "Sussan-Script.ttf")],
                    "note": "Monoline script thanh mảnh tinh tế",
                    "text": "I'm yours, always",
                    "size": 70,
                    "max_h": 90,
                },
                {
                    "slot": "Font 3",
                    "options": [("Pacifico", "Pacifico.ttf"), ("Atziluth Script", "Atziluth Script.ttf")],
                    "note": "Brush retro phóng khoáng, đọc rõ cỡ nhỏ",
                    "text": "I'm yours, always",
                    "size": 56,
                    "max_h": 80,
                },
            ],
        },
    ]

    base_kc = build_base_keychain_tile()
    tile_w, tile_h = 520, 780
    kc_resized = base_kc.resize((tile_w, tile_h), Image.Resampling.LANCZOS)
    sx = tile_w / 760.0
    sy = tile_h / 1140.0
    hook_cx = int(round(380 * sx))
    hook_cy = int(round(905 * sy))
    sub_cx = int(round(380 * sx))
    sub_cy = int(round(1018 * sy))

    PAD = 50
    COL_GAP = 42
    CARD_W = tile_w + 44
    CARD_H = tile_h + 118
    ROW_HEADER_H = 64
    ROW_GAP = 38
    TOP_TITLE_H = 132

    SHEET_W = PAD * 2 + CARD_W * 3 + COL_GAP * 2
    SHEET_H = TOP_TITLE_H + len(CASES) * (ROW_HEADER_H + CARD_H) + (len(CASES) - 1) * ROW_GAP + PAD

    sheet = Image.new("RGB", (SHEET_W, SHEET_H), (19, 21, 26))
    draw = ImageDraw.Draw(sheet)

    title_font = ImageFont.truetype(str(ui_bold_p), 40)
    subtitle_font = ImageFont.truetype(str(ui_reg_p), 22)
    row_title_font = ImageFont.truetype(str(ui_bold_p), 26)
    label_font = ImageFont.truetype(str(ui_bold_p), 24)
    note_font = ImageFont.truetype(str(ui_reg_p), 17)
    kc_sub_font = ImageFont.truetype(str(sub_p), 20)

    draw.text((PAD, 28), "4 TRƯỜNG HỢP FONT MỚI TỪ DỮ LIỆU ĐƠN THẬT & GOOGLE DRIVE", font=title_font, fill=(246, 245, 240))
    draw.text(
        (PAD, 80),
        "Tổng hợp từ 5,066 đơn hàng (received_orders_dump.jsonl) + 15 SKU cùng dòng trên Drive + 213 PSD D:\\Con Quạ  ·  Không sửa PSD gốc",
        font=subtitle_font,
        fill=(165, 170, 180),
    )

    y_cur = TOP_TITLE_H
    for case in CASES:
        accent = case["accent"]
        draw.rounded_rectangle([PAD, y_cur, SHEET_W - PAD, y_cur + 50], radius=10, fill=(31, 34, 42))
        draw.rounded_rectangle([PAD, y_cur, PAD + 10, y_cur + 50], radius=4, fill=accent)
        draw.text((PAD + 24, y_cur + 9), case["title"], font=row_title_font, fill=(244, 242, 236))
        y_cur += ROW_HEADER_H

        for ci, fspec in enumerate(case["fonts"]):
            x0 = PAD + ci * (CARD_W + COL_GAP)
            draw.rounded_rectangle([x0, y_cur, x0 + CARD_W, y_cur + CARD_H], radius=18, fill=(229, 225, 217))
            draw.rounded_rectangle([x0, y_cur + CARD_H - 98, x0 + CARD_W, y_cur + CARD_H], radius=18, fill=(28, 31, 38))
            draw.rectangle([x0, y_cur + CARD_H - 98, x0 + CARD_W, y_cur + CARD_H - 74], fill=(28, 31, 38))

            # Pick first installed font with glyph coverage
            chosen_disp = None
            chosen_p = None
            chosen_text = fspec["text"]
            for disp, pat in fspec["options"]:
                try:
                    _, fp = find_font_with_fallback(idx, [(disp, pat)])
                except FileNotFoundError:
                    continue
                if check_text_coverage(fp, chosen_text):
                    chosen_disp, chosen_p = disp, fp
                    break
                if check_text_coverage(fp, chosen_text.upper()):
                    chosen_disp, chosen_p, chosen_text = disp, fp, chosen_text.upper()
                    break
                alt = chosen_text.replace("'", "’")
                if check_text_coverage(fp, alt):
                    chosen_disp, chosen_p, chosen_text = disp, fp, alt
                    break
                if chosen_p is None:
                    chosen_disp, chosen_p = disp, fp

            if chosen_p is None:
                chosen_disp, chosen_p = find_font_with_fallback(idx, fspec["options"])

            kc = kc_resized.copy()
            kd = ImageDraw.Draw(kc)
            hook_font = fit_font_to_width(chosen_p, chosen_text, fspec["size"], max_width=390, max_height=fspec["max_h"])
            draw_tracked_centered(kd, hook_cx, hook_cy, chosen_text, hook_font, (246, 245, 240, 255), tracking=0)
            draw_tracked_centered(kd, sub_cx, sub_cy, "OLIVIA & JOSH", kc_sub_font, (246, 245, 240, 255), tracking=3)

            sheet.paste(kc, (x0 + (CARD_W - tile_w) // 2, y_cur + 8), mask=kc)

            draw.text((x0 + 22, y_cur + CARD_H - 88), f"{fspec['slot']}: {chosen_disp}", font=label_font, fill=accent)
            draw.text((x0 + 22, y_cur + CARD_H - 54), fspec["note"], font=note_font, fill=(216, 220, 228))
            draw.text((x0 + 22, y_cur + CARD_H - 30), f"File: {chosen_p.name}", font=note_font, fill=(145, 152, 166))
            print(f"[{case['title'][:12]}] {fspec['slot']}: {chosen_disp} -> {chosen_p.name} text={chosen_text!r} sz={hook_font.size}")

        y_cur += CARD_H + ROW_GAP

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT_PATH, "JPEG", quality=92, optimize=True)
    print(f"SAVED: {OUT_PATH} ({SHEET_W}x{SHEET_H}, {OUT_PATH.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
