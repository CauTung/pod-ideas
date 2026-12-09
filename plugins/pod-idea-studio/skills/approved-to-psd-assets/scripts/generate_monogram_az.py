"""Generate aligned monogram A-Z PNG assets (4:5 RGBA) and 6x5 preview sheets.

Renders supersampled 2x glyph masks with optional seamless pattern tiling,
anti-aliased outer contour stroke, dashed inner stitch line, transparent topper
placement (static or auto-aligned to top glyph peak), and bottom Safe Zone
clearance for PSD personalization.
"""

import argparse
import os
import string
from typing import Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def parse_size(spec: str) -> Tuple[int, int]:
    """Parse 'WxH' string into (width, height) tuple."""
    parts = spec.lower().split("x")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError(f"Invalid size '{spec}', expected 'WxH'")
    return int(parts[0].strip()), int(parts[1].strip())


def parse_hex_color(value: str) -> Tuple[int, int, int]:
    """Parse '#RRGGBB' or 'RRGGBB' hex string into (R, G, B) tuple."""
    cleaned = value.strip().lstrip("#")
    if len(cleaned) != 6:
        raise argparse.ArgumentTypeError(f"Invalid hex color '{value}', expected '#RRGGBB'")
    return int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16)


def resolve_font_path(explicit_font: Optional[str]) -> str:
    """Return a valid font file path, falling back across common bold Windows fonts."""
    if explicit_font:
        if not os.path.isfile(explicit_font):
            raise FileNotFoundError(f"Font file not found: {explicit_font}")
        return explicit_font

    local_app_data = os.environ.get("LOCALAPPDATA", "")
    candidates = [
        os.path.join(local_app_data, "Microsoft", "Windows", "Fonts", "Anja Eliane.ttf")
        if local_app_data
        else "",
        r"C:\Windows\Fonts\impact.ttf",
        r"C:\Windows\Fonts\ariblk.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
    ]
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    raise FileNotFoundError("No usable TrueType font found; please pass --font explicitly.")


def build_fill_layer(
    width: int,
    height: int,
    pattern_path: Optional[str],
    fill_color: Tuple[int, int, int],
    tile_size: int,
) -> np.ndarray:
    """Build an RGB array (H, W, 3) from a tiled pattern image or solid color."""
    if pattern_path:
        pat = Image.open(pattern_path).convert("RGB").resize((tile_size, tile_size), Image.LANCZOS)
        pat_arr = np.array(pat, dtype=np.uint8)
        reps_y = (height + tile_size - 1) // tile_size
        reps_x = (width + tile_size - 1) // tile_size
        return np.tile(pat_arr, (reps_y, reps_x, 1))[:height, :width, :]

    solid = np.zeros((height, width, 3), dtype=np.uint8)
    solid[:, :, 0] = fill_color[0]
    solid[:, :, 1] = fill_color[1]
    solid[:, :, 2] = fill_color[2]
    return solid


def analyze_top_slice(bin_in: np.ndarray) -> Tuple[int, float]:
    """Return (y_min, top_center_x) of the top 14% glyph slice."""
    ys, _ = np.where(bin_in > 0)
    if len(ys) == 0:
        return 0, bin_in.shape[1] / 2.0
    y_min = int(ys.min())
    y_max = int(ys.max())
    gh = y_max - y_min
    slice_end = y_min + max(30, int(round(0.14 * gh)))
    top_proj = bin_in[y_min:slice_end, :].any(axis=0)
    top_xs = np.where(top_proj)[0]
    if len(top_xs) == 0:
        return y_min, bin_in.shape[1] / 2.0
    return y_min, 0.5 * (int(top_xs.min()) + int(top_xs.max()))


def crop_and_scale_topper(topper_im: Image.Image, scale: float) -> Image.Image:
    """Crop topper to its visible alpha bounds and scale smoothly."""
    arr = np.array(topper_im.convert("RGBA"))
    ys, xs = np.where(arr[:, :, 3] > 10)
    if len(xs) == 0 or len(ys) == 0:
        return topper_im.convert("RGBA")
    cropped = topper_im.convert("RGBA").crop(
        (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    )
    if abs(scale - 1.0) > 1e-3:
        nw = max(1, int(round(cropped.size[0] * scale)))
        nh = max(1, int(round(cropped.size[1] * scale)))
        return cropped.resize((nw, nh), Image.LANCZOS)
    return cropped


def render_monogram_letter(
    ch: str,
    canvas_size: Tuple[int, int],
    font_path: str,
    font_size: int,
    max_letter_width: int,
    bottom_y: int,
    fill_rgb: np.ndarray,
    stroke_width: float,
    stroke_color: Tuple[int, int, int],
    add_stitch: bool,
    stitch_inset: float,
    stitch_color: Tuple[int, int, int],
    topper_im: Optional[Image.Image],
    topper_cropped: Optional[Image.Image],
    topper_mode: str,
    topper_offset_y: int,
) -> Image.Image:
    """Render one monogram letter (RGBA) with optional contour, stitch, and topper."""
    target_w, target_h = canvas_size
    ss = 2

    font = ImageFont.truetype(font_path, font_size)
    bb = font.getbbox(ch)
    gw = bb[2] - bb[0]
    if max_letter_width > 0 and gw > max_letter_width:
        scaled_pt = max(10, int(round(font_size * (max_letter_width / gw))))
        font = ImageFont.truetype(font_path, scaled_pt)

    mask_2x = Image.new("L", (target_w * ss, target_h * ss), 0)
    draw = ImageDraw.Draw(mask_2x)
    font_2x = ImageFont.truetype(font_path, font.size * ss)
    bb2 = font_2x.getbbox(ch)
    gw2 = bb2[2] - bb2[0]
    gh2 = bb2[3] - bb2[1]

    cx = target_w / 2.0
    x_draw = int(round(cx * ss - gw2 / 2.0 - bb2[0]))
    y_draw = int(round((bottom_y * ss - gh2) - bb2[1]))
    draw.text((x_draw, y_draw), ch, fill=255, font=font_2x)

    mask_1x = np.array(mask_2x.resize((target_w, target_h), Image.LANCZOS), dtype=np.uint8)
    bin_in = (mask_1x >= 128).astype(np.uint8)
    dist_in = cv2.distanceTransform(bin_in, cv2.DIST_L2, 5)
    fill_alpha = np.clip(dist_in / 1.5, 0.0, 1.0) * bin_in

    letter_arr = np.zeros((target_h, target_w, 4), dtype=np.uint8)
    if stroke_width > 0:
        dist_out = cv2.distanceTransform(1 - bin_in, cv2.DIST_L2, 5)
        outer_alpha = np.clip((stroke_width + 1.5 - dist_out) / 1.5, 0.0, 1.0)
        letter_arr[:, :, 3] = np.clip(outer_alpha * 255.0, 0, 255).astype(np.uint8)
        fa = fill_alpha[:, :, None]
        stroke_bg = np.array(stroke_color, dtype=np.float32)[None, None, :]
        blended_rgb = fill_rgb.astype(np.float32) * fa + stroke_bg * (1.0 - fa)
        letter_arr[:, :, :3] = np.clip(blended_rgb, 0, 255).astype(np.uint8)
    else:
        letter_arr[:, :, 3] = np.clip(fill_alpha * 255.0, 0, 255).astype(np.uint8)
        letter_arr[:, :, :3] = np.clip(fill_rgb.astype(np.float32) * fill_alpha[:, :, None], 0, 255).astype(
            np.uint8
        )

    if add_stitch:
        contour_band = (dist_in >= max(1.0, stitch_inset - 2.0)) & (dist_in <= stitch_inset + 2.0)
        if contour_band.any():
            ys_c, xs_c = np.where(contour_band)
            phase = ((xs_c + ys_c * 0.7) % 38) < 20
            letter_arr[ys_c[phase], xs_c[phase], :3] = stitch_color

    letter_im = Image.fromarray(letter_arr, mode="RGBA")
    if topper_im is None:
        return letter_im

    if topper_mode == "static":
        topper_layer = (
            topper_im if topper_im.size == (target_w, target_h) else topper_im.resize((target_w, target_h), Image.LANCZOS)
        )
        return Image.alpha_composite(letter_im, topper_layer)

    # auto-top mode: composite onto a padded temp canvas so coordinates are always >= 0.
    assert topper_cropped is not None
    y_min, top_cx = analyze_top_slice(bin_in)
    tw, th = topper_cropped.size
    paste_x = int(round(top_cx - tw / 2.0))
    paste_y = int(round(y_min + topper_offset_y - th))

    pad_x = max(600, -paste_x + 32, (paste_x + tw) - target_w + 32)
    pad_y = max(600, -paste_y + 32, (paste_y + th) - target_h + 32)
    temp = Image.new("RGBA", (target_w + 2 * pad_x, target_h + 2 * pad_y), (0, 0, 0, 0))
    temp.alpha_composite(letter_im, (pad_x, pad_y))
    temp.alpha_composite(topper_cropped, (pad_x + paste_x, pad_y + paste_y))
    return temp.crop((pad_x, pad_y, pad_x + target_w, pad_y + target_h))


def load_ui_font(size: int) -> ImageFont.ImageFont:
    """Load bold Arial for preview labels, falling back to Pillow's default font."""
    for path in (r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\arial.ttf"):
        if os.path.isfile(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def make_contact_sheet(folder: str, letters: str, out_path: str, title: str) -> None:
    """Build a 6x5 preview contact sheet from rendered letter PNGs."""
    items = [ch for ch in letters if os.path.isfile(os.path.join(folder, f"{ch}.png"))]
    if not items:
        raise FileNotFoundError(f"No matching <LETTER>.png files found in {folder}")

    cols = 6
    rows = max(1, (len(items) + cols - 1) // cols)
    tile_w, tile_h = 360, 450
    pad = 24
    header_h = 90
    sheet_w = cols * tile_w + (cols + 1) * pad
    sheet_h = header_h + rows * tile_h + (rows + 1) * pad

    sheet = Image.new("RGB", (sheet_w, sheet_h), (245, 242, 236))
    draw = ImageDraw.Draw(sheet)
    title_font = load_ui_font(40)
    lbl_font = load_ui_font(28)
    draw.text((pad, 24), title, fill=(30, 30, 30), font=title_font)

    for idx, ch in enumerate(items):
        r = idx // cols
        c = idx % cols
        x0 = pad + c * (tile_w + pad)
        y0 = header_h + pad + r * (tile_h + pad)
        draw.rectangle(
            [x0, y0, x0 + tile_w, y0 + tile_h],
            fill=(255, 255, 255),
            outline=(215, 210, 200),
            width=2,
        )
        im = Image.open(os.path.join(folder, f"{ch}.png")).convert("RGBA")
        w, h = im.size
        crop_box = (
            min(30, w // 10),
            min(40, h // 10),
            max(w - 30, w * 9 // 10),
            max(int(h * 0.78), h // 2),
        )
        crop_im = im.crop(crop_box).resize((tile_w - 20, tile_h - 45), Image.LANCZOS)
        sheet.paste(crop_im, (x0 + 10, y0 + 10), crop_im)
        draw.text((x0 + 14, y0 + tile_h - 36), ch, fill=(60, 60, 60), font=lbl_font)

    out_dir = os.path.dirname(os.path.abspath(out_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"Saved contact sheet: {out_path} ({sheet.size[0]}x{sheet.size[1]})")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate aligned A-Z monogram RGBA PNGs and contact sheet previews."
    )
    parser.add_argument("--output-dir", default=None, help="Output directory for <LETTER>.png files")
    parser.add_argument(
        "--letters",
        default=string.ascii_uppercase,
        help="Characters to render (default: A-Z)",
    )
    parser.add_argument("--font", default=None, help="Path to .ttf/.otf font")
    parser.add_argument("--pattern", default=None, help="Seamless pattern image to tile inside letters")
    parser.add_argument(
        "--fill-color",
        default="#C81E1E",
        type=parse_hex_color,
        help="Solid fill hex color when --pattern is omitted (default: #C81E1E)",
    )
    parser.add_argument("--tile-size", type=int, default=1380, help="Pattern tile size in px (default: 1380)")
    parser.add_argument(
        "--canvas-size",
        default="2000x2500",
        type=parse_size,
        help="Output canvas WxH (default: 2000x2500)",
    )
    parser.add_argument("--font-size", type=int, default=1255, help="Base font point size (default: 1255)")
    parser.add_argument(
        "--max-letter-width",
        type=int,
        default=960,
        help="Max glyph width in px before proportional scaling (default: 960)",
    )
    parser.add_argument(
        "--bottom-y",
        type=int,
        default=1805,
        help="Target glyph bottom Y coordinate to preserve bottom Safe Zone (default: 1805)",
    )
    parser.add_argument(
        "--stroke-width",
        type=float,
        default=22.0,
        help="Outer contour stroke width in px; 0 disables stroke (default: 22.0)",
    )
    parser.add_argument(
        "--stroke-color",
        default="#000000",
        type=parse_hex_color,
        help="Outer stroke hex color (default: #000000)",
    )
    parser.add_argument("--stitch", action="store_true", help="Add dashed inner stitch contour")
    parser.add_argument("--stitch-inset", type=float, default=18.0, help="Stitch inset distance in px (default: 18.0)")
    parser.add_argument(
        "--stitch-color",
        default="#0F0F0F",
        type=parse_hex_color,
        help="Stitch hex color (default: #0F0F0F)",
    )
    parser.add_argument("--topper", default=None, help="Optional transparent RGBA topper PNG")
    parser.add_argument(
        "--topper-mode",
        choices=["static", "auto-top"],
        default="auto-top",
        help="Topper placement mode: static overlay or auto-aligned to glyph top peak (default: auto-top)",
    )
    parser.add_argument("--topper-scale", type=float, default=1.0, help="Scale factor for auto-top topper")
    parser.add_argument(
        "--topper-offset-y",
        type=int,
        default=60,
        help="Overlap pixels below glyph top edge in auto-top mode (default: 60)",
    )
    parser.add_argument("--preview-out", default=None, help="Optional path to save contact sheet PNG")
    parser.add_argument("--preview-title", default="MONOGRAM A-Z PREVIEW", help="Contact sheet header title")
    parser.add_argument(
        "--sheet-only",
        action="store_true",
        help="Skip rendering letters and build --preview-out from existing PNGs",
    )
    parser.add_argument("--input-dir", default=None, help="Source directory when using --sheet-only")
    args = parser.parse_args()

    if args.sheet_only:
        src_dir = args.input_dir or args.output_dir
        if not src_dir or not args.preview_out:
            parser.error("--sheet-only requires (--input-dir or --output-dir) and --preview-out")
        make_contact_sheet(src_dir, args.letters, args.preview_out, args.preview_title)
        return

    if not args.output_dir:
        parser.error("--output-dir is required unless --sheet-only is set")

    font_path = resolve_font_path(args.font)
    os.makedirs(args.output_dir, exist_ok=True)
    target_w, target_h = args.canvas_size
    fill_rgb = build_fill_layer(target_w, target_h, args.pattern, args.fill_color, args.tile_size)

    topper_im = Image.open(args.topper).convert("RGBA") if args.topper else None
    topper_cropped = crop_and_scale_topper(topper_im, args.topper_scale) if topper_im else None

    for ch in args.letters:
        out_im = render_monogram_letter(
            ch=ch,
            canvas_size=args.canvas_size,
            font_path=font_path,
            font_size=args.font_size,
            max_letter_width=args.max_letter_width,
            bottom_y=args.bottom_y,
            fill_rgb=fill_rgb,
            stroke_width=args.stroke_width,
            stroke_color=args.stroke_color,
            add_stitch=args.stitch,
            stitch_inset=args.stitch_inset,
            stitch_color=args.stitch_color,
            topper_im=topper_im,
            topper_cropped=topper_cropped,
            topper_mode=args.topper_mode,
            topper_offset_y=args.topper_offset_y,
        )
        out_im.save(os.path.join(args.output_dir, f"{ch}.png"), format="PNG")

    print(f"Generated {len(args.letters)} letter PNGs in {args.output_dir} ({target_w}x{target_h} RGBA)")

    if args.preview_out:
        make_contact_sheet(args.output_dir, args.letters, args.preview_out, args.preview_title)


if __name__ == "__main__":
    main()
