#!/usr/bin/env python3
"""Generate Zero-Banana listing conversion cards: Size Spec Card & Before->After How-To Card.

100% PIL disk I/O (safe for Vietnamese Unicode paths on Windows; zero cv2.imread/imwrite).
Subcommands:
  - size-spec     : Draws crisp dimension callouts (in + cm), material specs, and a
                    mathematically scaled physical reference silhouette anchor.
  - before-after  : Renders a clean 2-step or 3-step personalization guide card with
                    arrow connectors and crisp balanced captions.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


# Real physical dimensions (width_in, height_in, label) for scale anchor silhouettes
SCALE_ANCHORS = {
    "wallet-card": (3.37, 2.125, "Standard Card\n3.37\" × 2.13\""),
    "quarter": (0.955, 0.955, "US Coin\n0.96\""),
    "house-key": (0.95, 2.25, "Standard Key\n2.25\""),
}


def load_font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    candidates = (
        (r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf")
        if bold
        else (r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf")
    )
    for cand in candidates:
        if Path(cand).is_file():
            try:
                return ImageFont.truetype(cand, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _theme_palette(theme: str) -> dict:
    if theme == "dark":
        return {
            "bg": (22, 24, 29),
            "card": (34, 38, 46),
            "ink": (244, 246, 250),
            "muted": (176, 184, 198),
            "line": (220, 192, 130),
            "border": (66, 72, 86),
            "anchor_fill": (62, 68, 82),
            "anchor_stroke": (150, 160, 180),
        }
    return {
        "bg": (248, 247, 244),
        "card": (255, 255, 255),
        "ink": (22, 24, 30),
        "muted": (92, 98, 110),
        "line": (36, 40, 48),
        "border": (222, 224, 230),
        "anchor_fill": (232, 235, 240),
        "anchor_stroke": (146, 154, 168),
    }


def _fit_contain(im: Image.Image, max_w: int, max_h: int) -> Image.Image:
    iw, ih = im.size
    sc = min(max_w / float(max(1, iw)), max_h / float(max(1, ih)))
    return im.resize((max(1, int(round(iw * sc))), max(1, int(round(ih * sc)))), Image.LANCZOS)


def _draw_arrow_h(dr: ImageDraw.ImageDraw, x0: int, x1: int, y: int, col: Tuple[int, int, int], width: int = 4) -> None:
    dr.line([(x0, y), (x1, y)], fill=col, width=width)
    dr.line([(x0, y - 14), (x0, y + 14)], fill=col, width=width)
    dr.line([(x1, y - 14), (x1, y + 14)], fill=col, width=width)
    ah = 14
    dr.polygon([(x0, y), (x0 + ah, y - 8), (x0 + ah, y + 8)], fill=col)
    dr.polygon([(x1, y), (x1 - ah, y - 8), (x1 - ah, y + 8)], fill=col)


def _draw_arrow_v(dr: ImageDraw.ImageDraw, x: int, y0: int, y1: int, col: Tuple[int, int, int], width: int = 4) -> None:
    dr.line([(x, y0), (x, y1)], fill=col, width=width)
    dr.line([(x - 14, y0), (x + 14, y0)], fill=col, width=width)
    dr.line([(x - 14, y1), (x + 14, y1)], fill=col, width=width)
    ah = 14
    dr.polygon([(x, y0), (x - 8, y0 + ah), (x + 8, y0 + ah)], fill=col)
    dr.polygon([(x, y1), (x - 8, y1 - ah), (x + 8, y1 - ah)], fill=col)


def _save_card(im: Image.Image, out_path: Path, quality: int = 92) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.suffix.lower() in (".jpg", ".jpeg"):
        im.convert("RGB").save(out_path, "JPEG", quality=quality, subsampling=0, optimize=True)
    else:
        im.convert("RGB").save(out_path, "PNG", optimize=True)
    print(f"[CARD] Saved ({im.size[0]}x{im.size[1]}): {out_path}")


def _draw_scale_anchor(
    dr: ImageDraw.ImageDraw,
    anchor_key: str,
    cx: int,
    bottom_y: int,
    px_per_in: float,
    pal: dict,
    f_sm: ImageFont.ImageFont,
) -> None:
    if anchor_key not in SCALE_ANCHORS:
        return
    aw_in, ah_in, label = SCALE_ANCHORS[anchor_key]
    aw = max(24, int(round(aw_in * px_per_in)))
    ah = max(24, int(round(ah_in * px_per_in)))
    x0 = cx - aw // 2
    y0 = bottom_y - ah
    if anchor_key == "quarter":
        dr.ellipse([x0, y0, x0 + aw, y0 + ah], fill=pal["anchor_fill"], outline=pal["anchor_stroke"], width=4)
    elif anchor_key == "house-key":
        # Minimalist geometric key silhouette
        bow_h = int(round(ah * 0.44))
        dr.ellipse([x0, y0, x0 + aw, y0 + bow_h], fill=pal["anchor_fill"], outline=pal["anchor_stroke"], width=4)
        hole_r = max(6, aw // 7)
        dr.ellipse([cx - hole_r, y0 + bow_h // 4 - hole_r, cx + hole_r, y0 + bow_h // 4 + hole_r], fill=pal["card"], outline=pal["anchor_stroke"], width=3)
        blade_w = max(12, int(round(aw * 0.28)))
        dr.rectangle([cx - blade_w // 2, y0 + bow_h - 6, cx + blade_w // 2, bottom_y], fill=pal["anchor_fill"], outline=pal["anchor_stroke"], width=3)
    else:
        dr.rounded_rectangle([x0, y0, x0 + aw, y0 + ah], radius=max(10, int(round(px_per_in * 0.12))), fill=pal["anchor_fill"], outline=pal["anchor_stroke"], width=4)
        # Subtle card chip rectangle
        chip_w = max(10, aw // 7)
        chip_h = max(8, ah // 5)
        dr.rounded_rectangle([x0 + aw // 8, y0 + ah // 3, x0 + aw // 8 + chip_w, y0 + ah // 3 + chip_h], radius=4, outline=pal["anchor_stroke"], width=2)

    tb = dr.multiline_textbbox((0, 0), label, font=f_sm, align="center", spacing=4)
    tw = tb[2] - tb[0]
    dr.multiline_text((cx - tw / 2.0, bottom_y + 18), label, font=f_sm, fill=pal["muted"], align="center", spacing=4)


def cmd_size_spec(args: argparse.Namespace) -> int:
    pal = _theme_palette(args.theme)
    cw, ch = 1600, 1600
    canvas = Image.new("RGB", (cw, ch), pal["bg"])
    dr = ImageDraw.Draw(canvas)
    f_title = load_font(62, bold=True)
    f_sub = load_font(30, bold=False)
    f_dim = load_font(32, bold=True)
    f_sm = load_font(26, bold=False)

    title = args.title or "PRODUCT DIMENSIONS"
    tb = dr.textbbox((0, 0), title, font=f_title)
    dr.text(((cw - (tb[2] - tb[0])) / 2.0, 68), title, font=f_title, fill=pal["ink"])
    if args.material:
        mb = dr.textbbox((0, 0), args.material, font=f_sub)
        dr.text(((cw - (mb[2] - mb[0])) / 2.0, 152), args.material, font=f_sub, fill=pal["muted"])

    # Main stage panel
    stage_box = [70, 224, cw - 70, 1220]
    dr.rounded_rectangle(stage_box, radius=28, fill=pal["card"], outline=pal["border"], width=3)

    prod_im = Image.open(args.product).convert("RGBA")
    has_anchor = args.anchor in SCALE_ANCHORS
    max_prod_h = 680
    max_prod_w = 720 if has_anchor else 980

    # Derive unified px/in scale so product and scale anchor share exact real-world ratio
    anchor_w_in = SCALE_ANCHORS[args.anchor][0] if has_anchor else 0.0
    anchor_h_in = SCALE_ANCHORS[args.anchor][1] if has_anchor else 0.0
    total_w_in = args.width_in + (anchor_w_in + 0.9 if has_anchor else 0.0)
    max_h_in = max(args.height_in, anchor_h_in)
    px_per_in = min(max_prod_w / max(0.2, args.width_in), max_prod_h / max(0.2, max_h_in), 1080.0 / max(0.2, total_w_in))

    target_pw = max(60, int(round(args.width_in * px_per_in)))
    target_ph = max(60, int(round(args.height_in * px_per_in)))
    prod_fit = _fit_contain(prod_im, target_pw, target_ph)
    pw, ph = prod_fit.size

    baseline_y = 1040
    if has_anchor:
        anchor_px_w = int(round(anchor_w_in * px_per_in))
        gap_px = 140
        group_w = pw + gap_px + anchor_px_w
        prod_x = (cw - group_w) // 2
        anchor_cx = prod_x + pw + gap_px + anchor_px_w // 2
    else:
        prod_x = (cw - pw) // 2
        anchor_cx = 0
    prod_y = baseline_y - ph

    canvas.paste(prod_fit, (prod_x, prod_y), prod_fit)

    # Dimension arrows (in + cm)
    w_cm = args.width_in * 2.54
    h_cm = args.height_in * 2.54
    w_lbl = f"{args.width_in:.2f}\" ({w_cm:.1f} cm)"
    h_lbl = f"{args.height_in:.2f}\" ({h_cm:.1f} cm)"
    _draw_arrow_h(dr, prod_x, prod_x + pw, baseline_y + 42, pal["line"], width=4)
    wb = dr.textbbox((0, 0), w_lbl, font=f_dim)
    dr.text((prod_x + (pw - (wb[2] - wb[0])) / 2.0, baseline_y + 68), w_lbl, font=f_dim, fill=pal["ink"])

    _draw_arrow_v(dr, prod_x - 42, prod_y, prod_y + ph, pal["line"], width=4)
    hb = dr.textbbox((0, 0), h_lbl, font=f_dim)
    # Place height label neatly left or above-left of vertical arrow
    h_lbl_x = max(92, prod_x - 64 - (hb[2] - hb[0]))
    dr.text((h_lbl_x, prod_y + (ph - (hb[3] - hb[1])) / 2.0), h_lbl, font=f_dim, fill=pal["ink"])

    if has_anchor:
        _draw_scale_anchor(dr, args.anchor, anchor_cx, baseline_y, px_per_in, pal, f_sm)

    # Footer specs & bullets
    bullets: List[str] = list(args.bullet or [])
    if args.thickness_mm is not None:
        bullets.insert(0, f"Thickness: {args.thickness_mm:.1f} mm ({args.thickness_mm / 25.4:.2f}\")")
    if bullets:
        strip_y = 1272
        cols = min(3, max(1, len(bullets)))
        gap = 28
        avail_w = cw - 140 - gap * (cols - 1)
        bw = avail_w // cols
        for idx, btxt in enumerate(bullets[:3]):
            bx0 = 70 + idx * (bw + gap)
            dr.rounded_rectangle([bx0, strip_y, bx0 + bw, strip_y + 128], radius=20, fill=pal["card"], outline=pal["border"], width=2)
            btb = dr.multiline_textbbox((0, 0), btxt, font=f_sub, align="center", spacing=6)
            dr.multiline_text((bx0 + (bw - (btb[2] - btb[0])) / 2.0, strip_y + (128 - (btb[3] - btb[1])) / 2.0 - 4), btxt, font=f_sub, fill=pal["ink"], align="center", spacing=6)

    foot = "Note: Manual measurement may vary slightly (~0.05–0.1 in)."
    fb = dr.textbbox((0, 0), foot, font=f_sm)
    dr.text(((cw - (fb[2] - fb[0])) / 2.0, 1480), foot, font=f_sm, fill=pal["muted"])
    _save_card(canvas, args.out, quality=args.quality)
    return 0


def cmd_before_after(args: argparse.Namespace) -> int:
    pal = _theme_palette(args.theme)
    cw, ch = 1600, 1600
    canvas = Image.new("RGB", (cw, ch), pal["bg"])
    dr = ImageDraw.Draw(canvas)
    f_title = load_font(60, bold=True)
    f_sub = load_font(30, bold=False)
    f_step = load_font(32, bold=True)
    f_cap = load_font(26, bold=False)

    title = args.title or "HOW PERSONALIZATION WORKS"
    tb = dr.textbbox((0, 0), title, font=f_title)
    dr.text(((cw - (tb[2] - tb[0])) / 2.0, 86), title, font=f_title, fill=pal["ink"])
    if args.subtitle:
        sb = dr.textbbox((0, 0), args.subtitle, font=f_sub)
        dr.text(((cw - (sb[2] - sb[0])) / 2.0, 174), args.subtitle, font=f_sub, fill=pal["muted"])

    raw_imgs: List[Path] = [args.before]
    if args.middle:
        raw_imgs.append(args.middle)
    raw_imgs.append(args.after)
    n = len(raw_imgs)
    default_labels = (
        ["1. Upload Your Photo", "2. Final Custom Product"]
        if n == 2
        else ["1. Your Photo", "2. Art Preparation", "3. Final Product"]
    )
    labels = list(args.step_label or [])
    while len(labels) < n:
        labels.append(default_labels[len(labels)])

    gap = 78 if n == 2 else 52
    margin = 76
    card_w = (cw - 2 * margin - (n - 1) * gap) // n
    card_h = 980
    card_y = 290

    for idx, p in enumerate(raw_imgs):
        cx0 = margin + idx * (card_w + gap)
        dr.rounded_rectangle([cx0, card_y, cx0 + card_w, card_y + card_h], radius=28, fill=pal["card"], outline=pal["border"], width=3)

        # Step pill header
        pill_h = 74
        pill_txt = f"STEP {idx + 1}"
        pb = dr.textbbox((0, 0), pill_txt, font=f_step)
        dr.text((cx0 + (card_w - (pb[2] - pb[0])) / 2.0, card_y + 28), pill_txt, font=f_step, fill=pal["line"])

        # Fit image cleanly inside frame
        im = Image.open(p).convert("RGBA")
        inner_pad = 30
        img_box_w = card_w - 2 * inner_pad
        img_box_h = card_h - pill_h - 140
        fit = _fit_contain(im, img_box_w, img_box_h)
        ix = cx0 + (card_w - fit.size[0]) // 2
        iy = card_y + pill_h + 24 + (img_box_h - fit.size[1]) // 2
        canvas.paste(fit, (ix, iy), fit)

        # Bottom caption
        cap = labels[idx]
        cb = dr.multiline_textbbox((0, 0), cap, font=f_cap, align="center", spacing=6)
        dr.multiline_text(
            (cx0 + (card_w - (cb[2] - cb[0])) / 2.0, card_y + card_h - 92),
            cap,
            font=f_cap,
            fill=pal["ink"],
            align="center",
            spacing=6,
        )

        # Connector arrow to next card
        if idx < n - 1:
            ax0 = cx0 + card_w + 10
            ax1 = cx0 + card_w + gap - 10
            ay = card_y + card_h // 2
            dr.line([(ax0, ay), (ax1 - 12, ay)], fill=pal["line"], width=6)
            dr.polygon([(ax1, ay), (ax1 - 22, ay - 16), (ax1 - 22, ay + 16)], fill=pal["line"])

    foot = "Ready to gift — customized to match your uploaded photo and text."
    fb = dr.textbbox((0, 0), foot, font=f_sub)
    dr.text(((cw - (fb[2] - fb[0])) / 2.0, 1380), foot, font=f_sub, fill=pal["muted"])
    _save_card(canvas, args.out, quality=args.quality)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render Zero-Banana listing Size Spec & Before->After personalization guide cards."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_sz = sub.add_parser("size-spec", help="Render a Size Spec Card with dimension arrows and physical scale anchor.")
    p_sz.add_argument("--product", type=Path, required=True, help="Product image PNG (RGBA recommended)")
    p_sz.add_argument("--width-in", type=float, required=True, help="Product width in inches")
    p_sz.add_argument("--height-in", type=float, required=True, help="Product height in inches")
    p_sz.add_argument("--thickness-mm", type=float, default=None, help="Optional thickness in mm")
    p_sz.add_argument("--material", type=str, default=None, help="Optional material subtitle")
    p_sz.add_argument("--bullet", action="append", default=[], help="Footer highlight badge (repeatable up to 3)")
    p_sz.add_argument("--anchor", choices=["wallet-card", "quarter", "house-key", "none"], default="quarter")
    p_sz.add_argument("--title", type=str, default=None)
    p_sz.add_argument("--theme", choices=["light", "dark"], default="light")
    p_sz.add_argument("--quality", type=int, default=92)
    p_sz.add_argument("--out", type=Path, required=True)
    p_sz.set_defaults(func=cmd_size_spec)

    p_ba = sub.add_parser("before-after", help="Render a 2-step or 3-step personalization guide card.")
    p_ba.add_argument("--before", type=Path, required=True, help="Step 1 image (raw upload)")
    p_ba.add_argument("--middle", type=Path, default=None, help="Optional Step 2 image (e.g. prepared art)")
    p_ba.add_argument("--after", type=Path, required=True, help="Final step image (finished product)")
    p_ba.add_argument("--step-label", action="append", default=[], help="Custom step caption (repeatable)")
    p_ba.add_argument("--title", type=str, default=None)
    p_ba.add_argument("--subtitle", type=str, default=None)
    p_ba.add_argument("--theme", choices=["light", "dark"], default="light")
    p_ba.add_argument("--quality", type=int, default=92)
    p_ba.add_argument("--out", type=Path, required=True)
    p_ba.set_defaults(func=cmd_before_after)

    args = parser.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
