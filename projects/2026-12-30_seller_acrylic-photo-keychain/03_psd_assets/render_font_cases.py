"""Render a 3x3 visual comparison sheet showing 3 maximally contrasting Font Cases
(3 fonts each = 9 real acrylic keychain previews) with exact font names labeled.
Reads existing assets in 03_psd_assets/assets/ — DOES NOT modify any PSD files.
"""
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"D:\Tài Liệu\pod-ideas\projects\2026-12-30_seller_acrylic-photo-keychain")
ASSETS = ROOT / "03_psd_assets" / "assets"
OUT_PATH = ROOT / "03_psd_assets" / "previews" / "FONT_3_CASES_COMPARISON.jpg"

FONT_DIRS = [
    Path(r"C:\Windows\Fonts"),
    Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "Windows" / "Fonts",
]


def find_font_file(candidates: list[str]) -> Path:
    idx: dict[str, Path] = {}
    for d in FONT_DIRS:
        if d.exists():
            for p in d.iterdir():
                if p.suffix.lower() in (".ttf", ".otf"):
                    idx.setdefault(p.name.lower(), p)
    for c in candidates:
        if c.lower() in idx:
            return idx[c.lower()]
    raise FileNotFoundError(f"None of these fonts found: {candidates}")


def check_text_coverage(font_path: Path, text: str) -> bool:
    """Quick check via fontTools if available; falls back to True."""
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
    """Composite the black keychain body + clipped couple photo + divider dash
    cropped cleanly from full 1200x2400 assets to [220..980, 1230..2370]."""
    body = Image.open(ASSETS / "body_black.png").convert("RGBA")
    mask = Image.open(ASSETS / "photo_1_mask.png").convert("RGBA").split()[3]
    photo = Image.open(ASSETS / "sample_couple_photo.png").convert("RGBA")
    dash = Image.open(ASSETS / "divider_dash_white.png").convert("RGBA")

    comp = Image.new("RGBA", body.size, (0, 0, 0, 0))
    comp.alpha_composite(body)

    # Apply rounded photo window mask to sample photo
    clipped = Image.new("RGBA", body.size, (0, 0, 0, 0))
    clipped.paste(photo, (0, 0), mask=mask)
    comp.alpha_composite(clipped)
    comp.alpha_composite(dash)

    # Crop tightly around bottom keychain body
    return comp.crop((220, 1230, 980, 2370))  # 760 x 1140


def draw_tracked_centered(draw: ImageDraw.ImageDraw, cx: int, cy: int, text: str, font: ImageFont.FreeTypeFont, color: tuple, tracking: int = 0) -> None:
    advances = []
    for ch in text:
        try:
            advances.append(font.getlength(ch))
        except Exception:
            b = draw.textbbox((0, 0), ch, font=font)
            advances.append(b[2] - b[0])
    total_w = sum(advances) + tracking * max(0, len(text) - 1)
    # Use full-string vertical bbox to center accurately vertically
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
    while sz >= 22:
        f = ImageFont.truetype(str(font_path), sz)
        b = td.textbbox((0, 0), text, font=f)
        w = b[2] - b[0]
        h = b[3] - b[1]
        if w <= max_width and h <= max_height:
            return f
        sz -= 2
    return ImageFont.truetype(str(font_path), 22)


def main() -> None:
    ui_bold_p = find_font_file(["seguisb.ttf", "arialbd.ttf", "Montserrat-Bold.ttf"])
    ui_reg_p = find_font_file(["segoeui.ttf", "arial.ttf", "Montserrat-Regular.ttf"])
    sub_p = find_font_file(["Montserrat-Medium.ttf", "CenturyGothic.ttf", "GOTHIC.TTF", "segoeui.ttf"])

    CASES = [
        {
            "title": "TRƯỜNG HỢP 1 — CLASSIC KEEPSAKE TRIO  (Bán chạy Etsy/Amazon · 3 thế giới đối lập hoàn toàn)",
            "accent": (242, 169, 59),
            "fonts": [
                {
                    "slot": "Font 1",
                    "display": "212 Moon Child Sans",
                    "note": "Cao gầy viết tay (kiểu Polaroid gốc)",
                    "files": ["212 Moon Child Sans.otf", "Donovan Display Skinny Medium.ttf"],
                    "text": "I'M YOURS, ALWAYS",
                    "size": 58,
                    "max_h": 74,
                },
                {
                    "slot": "Font 2",
                    "display": "Great Vibes",
                    "note": "Calligraphy bay bổng lãng mạn",
                    "files": ["GreatVibes-Regular.ttf", "Aston Script.ttf", "Allura-Regular.ttf"],
                    "text": "I'm yours, always",
                    "size": 82,
                    "max_h": 92,
                },
                {
                    "slot": "Font 3",
                    "display": "ELEGANT TYPEWRITER",
                    "note": "Máy đánh chữ vintage hoài niệm",
                    "files": ["ELEGANT TYPEWRITER Regular.ttf", "ELEGANT TYPEWRITER Bold.ttf"],
                    "text": "I'm yours, always",
                    "size": 48,
                    "max_h": 68,
                },
            ],
        },
        {
            "title": "TRƯỜNG HỢP 2 — BOUTIQUE LUXURY & EDITORIAL  (Sang trọng · quà kỷ niệm cao cấp)",
            "accent": (110, 193, 228),
            "fonts": [
                {
                    "slot": "Font 1",
                    "display": "Cinzel",
                    "note": "Serif La Mã khắc trang sức",
                    "files": ["Cinzel-Regular.otf", "Cinzel-Bold.otf"],
                    "text": "I'M YOURS, ALWAYS",
                    "size": 46,
                    "max_h": 64,
                },
                {
                    "slot": "Font 2",
                    "display": "Brittany Signature",
                    "note": "Chữ ký tay boutique hiện đại",
                    "files": ["BrittanySignature.ttf", "Authentic Signature.otf", "AlexBrush-Regular.ttf"],
                    "text": "I'm yours, always",
                    "size": 64,
                    "max_h": 92,
                },
                {
                    "slot": "Font 3",
                    "display": "Montserrat Medium",
                    "note": "Sans hình học tối giản, rõ ở 200px",
                    "files": ["Montserrat-Medium.ttf", "Montserrat-Regular.ttf"],
                    "text": "I'M YOURS, ALWAYS",
                    "size": 40,
                    "max_h": 60,
                },
            ],
        },
        {
            "title": "TRƯỜNG HỢP 3 — PLAYFUL CUTE & RETRO COUPLE  (Dễ thương · nổi bật cá tính)",
            "accent": (232, 121, 148),
            "fonts": [
                {
                    "slot": "Font 1",
                    "display": "Cooper Black",
                    "note": "Retro béo tròn ấm áp cực bắt mắt",
                    "files": ["CooperBlack-Std.otf", "CooperBlack-StdItal.otf"],
                    "text": "I'm yours, always",
                    "size": 52,
                    "max_h": 74,
                },
                {
                    "slot": "Font 2",
                    "display": "Lobster 1.4",
                    "note": "Script đậm mềm, đọc cực nét cỡ nhỏ",
                    "files": ["Lobster 1.4.otf", "DancingScript-Bold.ttf"],
                    "text": "I'm yours, always",
                    "size": 64,
                    "max_h": 82,
                },
                {
                    "slot": "Font 3",
                    "display": "Donovan Display Skinny",
                    "note": "Tall skinny mảnh gọn, tương phản mạnh",
                    "files": ["Donovan Display Skinny Bold.ttf", "Oswald-Light.ttf"],
                    "text": "I'M YOURS, ALWAYS",
                    "size": 64,
                    "max_h": 78,
                },
            ],
        },
    ]

    base_kc = build_base_keychain_tile()  # 760 x 1140
    # Resize keychain neatly for each grid cell
    tile_w, tile_h = 540, 810
    kc_resized = base_kc.resize((tile_w, tile_h), Image.Resampling.LANCZOS)
    sx = tile_w / 760.0
    sy = tile_h / 1140.0
    # Original text centers in 1200x2400 -> crop(220,1230) -> (380, 908) and (380, 1018)
    hook_cx = int(round(380 * sx))
    hook_cy = int(round(905 * sy))
    sub_cx = int(round(380 * sx))
    sub_cy = int(round(1018 * sy))

    # Sheet geometry
    PAD = 54
    COL_GAP = 46
    CARD_W = tile_w + 48
    CARD_H = tile_h + 116
    ROW_HEADER_H = 68
    ROW_GAP = 44
    TOP_TITLE_H = 136

    SHEET_W = PAD * 2 + CARD_W * 3 + COL_GAP * 2
    SHEET_H = TOP_TITLE_H + len(CASES) * (ROW_HEADER_H + CARD_H) + (len(CASES) - 1) * ROW_GAP + PAD

    sheet = Image.new("RGB", (SHEET_W, SHEET_H), (19, 21, 26))
    draw = ImageDraw.Draw(sheet)

    title_font = ImageFont.truetype(str(ui_bold_p), 42)
    subtitle_font = ImageFont.truetype(str(ui_reg_p), 24)
    row_title_font = ImageFont.truetype(str(ui_bold_p), 28)
    label_font = ImageFont.truetype(str(ui_bold_p), 25)
    note_font = ImageFont.truetype(str(ui_reg_p), 17)
    kc_sub_font = ImageFont.truetype(str(sub_p), 21)

    draw.text((PAD, 30), "3 TRƯỜNG HỢP PHỐI FONT ĐỐI LẬP — ACRYLIC PHOTO KEYCHAIN", font=title_font, fill=(246, 245, 240))
    draw.text(
        (PAD, 84),
        "Lọc từ 213 file PSD trong D:\\Con Quạ & kho font máy  ·  Không chỉnh sửa PSD gốc  ·  Text mẫu: \"I'm yours, always\" / \"OLIVIA & JOSH\"",
        font=subtitle_font,
        fill=(165, 170, 180),
    )

    y_cur = TOP_TITLE_H
    for case in CASES:
        accent = case["accent"]
        # Row accent header bar
        draw.rounded_rectangle([PAD, y_cur, SHEET_W - PAD, y_cur + 52], radius=10, fill=(31, 34, 42))
        draw.rounded_rectangle([PAD, y_cur, PAD + 10, y_cur + 52], radius=4, fill=accent)
        draw.text((PAD + 26, y_cur + 10), case["title"], font=row_title_font, fill=(244, 242, 236))
        y_cur += ROW_HEADER_H

        for ci, fspec in enumerate(case["fonts"]):
            x0 = PAD + ci * (CARD_W + COL_GAP)
            # Card container (warm stone inner backdrop so keychain pops naturally!)
            draw.rounded_rectangle([x0, y_cur, x0 + CARD_W, y_cur + CARD_H], radius=18, fill=(229, 225, 217))
            # Dark footer strip for razor-sharp font name & note
            draw.rounded_rectangle([x0, y_cur + CARD_H - 96, x0 + CARD_W, y_cur + CARD_H], radius=18, fill=(28, 31, 38))
            draw.rectangle([x0, y_cur + CARD_H - 96, x0 + CARD_W, y_cur + CARD_H - 72], fill=(28, 31, 38))

            # Pick first installed font with full glyph coverage
            chosen_p = None
            chosen_text = fspec["text"]
            for cand in fspec["files"]:
                try:
                    fp = find_font_file([cand])
                except FileNotFoundError:
                    continue
                if check_text_coverage(fp, chosen_text):
                    chosen_p = fp
                    break
                if check_text_coverage(fp, chosen_text.upper()):
                    chosen_p = fp
                    chosen_text = chosen_text.upper()
                    break
                # Try replacing straight apostrophe with curly or vice versa
                alt = chosen_text.replace("'", "’")
                if check_text_coverage(fp, alt):
                    chosen_p = fp
                    chosen_text = alt
                    break
                if chosen_p is None:
                    chosen_p = fp
            if chosen_p is None:
                chosen_p = find_font_file(fspec["files"])

            kc = kc_resized.copy()
            kd = ImageDraw.Draw(kc)
            hook_font = fit_font_to_width(chosen_p, chosen_text, fspec["size"], max_width=405, max_height=fspec["max_h"])
            draw_tracked_centered(kd, hook_cx, hook_cy, chosen_text, hook_font, (246, 245, 240, 255), tracking=0)
            draw_tracked_centered(kd, sub_cx, sub_cy, "OLIVIA & JOSH", kc_sub_font, (246, 245, 240, 255), tracking=3)

            # Paste keychain centered horizontally in card upper area
            sheet.paste(kc, (x0 + (CARD_W - tile_w) // 2, y_cur + 8), mask=kc)

            # Print exact font name & Vietnamese note below card
            line1 = f"{fspec['slot']}: {fspec['display']}"
            line2 = f"{fspec['note']}"
            line3 = f"File: {chosen_p.name}"
            draw.text((x0 + 22, y_cur + CARD_H - 86), line1, font=label_font, fill=accent)
            draw.text((x0 + 22, y_cur + CARD_H - 53), line2, font=note_font, fill=(216, 220, 228))
            draw.text((x0 + 22, y_cur + CARD_H - 29), line3, font=note_font, fill=(145, 152, 166))
            print(f"[{case['title'][:12]}] {fspec['slot']}: {fspec['display']} -> {chosen_p.name} text={chosen_text!r} sz={hook_font.size}")

        y_cur += CARD_H + ROW_GAP

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT_PATH, "JPEG", quality=92, optimize=True)
    print(f"SAVED: {OUT_PATH} ({SHEET_W}x{SHEET_H}, {OUT_PATH.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
