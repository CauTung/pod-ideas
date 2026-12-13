"""Recolor a neutral silver/white Master Asset into pixel-locked multi-colorway sets.

Generates consistent bg1..bg9 (or custom palette) PNGs preserving exact geometry,
alpha transparency, and PSD structural_sig across all variants. Supports solid
5-stop luminance Gradient Mapping, symmetrical multi-hue Rainbow mode, and optional
back+front compositing onto a solid color with manifest JSON export.
"""

import argparse
import json
import os
from typing import Dict, List, Optional, Tuple

import numpy as np
from PIL import Image


# Stops are (luminance_pos, (R, G, B)) for:
# 0.00 shadow -> 0.22 deep mid -> 0.52 vivid saturated peak -> 0.82 glowing tint -> 1.00 white core
DEFAULT_9_PRESETS: Dict[str, Dict[str, object]] = {
    "1_gold": {
        "number": "1",
        "label": "Gold",
        "tint": "#F5C249",
        "stops": [
            (0.00, (24, 12, 0)),
            (0.22, (145, 82, 6)),
            (0.52, (242, 175, 22)),
            (0.82, (255, 218, 92)),
            (1.00, (255, 255, 255)),
        ],
    },
    "2_silver": {
        "number": "2",
        "label": "Silver",
        "tint": "#DCE6F2",
        "stops": [
            (0.00, (10, 16, 28)),
            (0.22, (74, 94, 122)),
            (0.52, (152, 174, 202)),
            (0.82, (222, 232, 246)),
            (1.00, (255, 255, 255)),
        ],
    },
    "3_pink": {
        "number": "3",
        "label": "Pink",
        "tint": "#FF8AB8",
        "stops": [
            (0.00, (38, 4, 20)),
            (0.22, (168, 40, 92)),
            (0.52, (248, 96, 156)),
            (0.82, (255, 178, 212)),
            (1.00, (255, 255, 255)),
        ],
    },
    "4_purple": {
        "number": "4",
        "label": "Purple",
        "tint": "#C682FF",
        "stops": [
            (0.00, (20, 4, 42)),
            (0.22, (104, 24, 178)),
            (0.52, (182, 74, 250)),
            (0.82, (222, 164, 255)),
            (1.00, (255, 255, 255)),
        ],
    },
    "5_blue": {
        "number": "5",
        "label": "Blue",
        "tint": "#58A6FF",
        "stops": [
            (0.00, (4, 16, 48)),
            (0.22, (18, 72, 186)),
            (0.52, (48, 138, 252)),
            (0.82, (148, 206, 255)),
            (1.00, (255, 255, 255)),
        ],
    },
    "6_teal": {
        "number": "6",
        "label": "Teal",
        "tint": "#45E0D0",
        "stops": [
            (0.00, (2, 30, 32)),
            (0.22, (10, 120, 118)),
            (0.52, (32, 202, 190)),
            (0.82, (132, 242, 232)),
            (1.00, (255, 255, 255)),
        ],
    },
    "7_red": {
        "number": "7",
        "label": "Red",
        "tint": "#FF4D5E",
        "stops": [
            (0.00, (40, 2, 6)),
            (0.22, (172, 10, 22)),
            (0.52, (238, 24, 44)),
            (0.82, (255, 96, 112)),
            (1.00, (255, 255, 255)),
        ],
    },
    "8_orange": {
        "number": "8",
        "label": "Orange",
        "tint": "#FF8024",
        "stops": [
            (0.00, (42, 8, 0)),
            (0.22, (186, 52, 2)),
            (0.52, (252, 98, 10)),
            (0.82, (255, 168, 68)),
            (1.00, (255, 255, 255)),
        ],
    },
    "9_rainbow": {
        "number": "9",
        "label": "Rainbow",
        "tint": "#C9B3FF",
        "mode": "rainbow",
    },
}


def parse_size(spec: str) -> Tuple[int, int]:
    """Parse 'WxH' string into (width, height) tuple."""
    parts = spec.lower().split("x")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError(f"Invalid size '{spec}', expected 'WxH'")
    return int(parts[0].strip()), int(parts[1].strip())


def parse_hex_color(value: str) -> Tuple[int, int, int]:
    """Parse '#RRGGBB' hex string into (R, G, B) tuple."""
    cleaned = value.strip().lstrip("#")
    if len(cleaned) != 6:
        raise argparse.ArgumentTypeError(f"Invalid hex color '{value}', expected '#RRGGBB'")
    return int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16)


def compute_effective_luminance(rgb: np.ndarray, alpha: Optional[np.ndarray]) -> np.ndarray:
    """Compute [0, 1] luminance preserving interior shading and avoiding washed-out glow."""
    luma = (0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]) / 255.0
    if alpha is not None:
        a_norm = alpha / 255.0
        luma = luma * (0.45 + 0.55 * a_norm)
    return np.clip(luma, 0.0, 1.0).astype(np.float32)


def apply_gradient_map(luma: np.ndarray, stops: List[Tuple[float, Tuple[int, int, int]]]) -> np.ndarray:
    """Interpolate a 1D luminance array through RGB color stops."""
    ordered = sorted(stops, key=lambda item: item[0])
    positions = np.array([s[0] for s in ordered], dtype=np.float32)
    colors = np.array([s[1] for s in ordered], dtype=np.float32)

    flat = luma.ravel()
    out = np.empty((flat.size, 3), dtype=np.float32)
    for ch in range(3):
        out[:, ch] = np.interp(flat, positions, colors[:, ch])
    return out.reshape(luma.shape[0], luma.shape[1], 3)


def apply_rainbow_map(luma: np.ndarray) -> np.ndarray:
    """Apply symmetrical multi-hue rainbow spectrum across canvas mapped by luminance."""
    h, w = luma.shape
    xs = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
    ys = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]

    # Symmetrical field scaled to artwork span (~78% half-width) so outer wingtips hit violet/pink
    abs_x = np.clip(np.abs(xs) / 0.78, 0.0, 1.0)
    radial = np.clip(np.sqrt((xs * 1.12) ** 2 + ((ys - 0.06) * 0.90) ** 2), 0.0, 1.0)
    t = np.clip(0.75 * abs_x + 0.25 * radial, 0.0, 1.0)

    hue_stops = [
        (0.00, (255, 218, 60)),
        (0.20, (82, 235, 132)),
        (0.42, (35, 215, 255)),
        (0.62, (68, 122, 255)),
        (0.80, (186, 68, 255)),
        (1.00, (255, 64, 168)),
    ]
    h_pos = np.array([s[0] for s in hue_stops], dtype=np.float32)
    h_col = np.array([s[1] for s in hue_stops], dtype=np.float32)

    flat_t = t.ravel()
    hue_rgb = np.empty((flat_t.size, 3), dtype=np.float32)
    for ch in range(3):
        hue_rgb[:, ch] = np.interp(flat_t, h_pos, h_col[:, ch])
    hue_rgb = hue_rgb.reshape(h, w, 3)

    # Shape brightness from deep tinted shadows -> vivid spectrum -> luminous tint -> white core
    shadow = hue_rgb * 0.14
    deep_mid = hue_rgb * 0.65
    vivid = np.clip(hue_rgb * 1.08, 0.0, 255.0)
    pastel = np.clip(hue_rgb * 0.68 + 255.0 * 0.32, 0.0, 255.0)
    white = np.full_like(hue_rgb, 255.0)

    out = np.zeros_like(hue_rgb)
    m1 = luma < 0.22
    m2 = (luma >= 0.22) & (luma < 0.54)
    m3 = (luma >= 0.54) & (luma < 0.86)
    m4 = luma >= 0.86

    if np.any(m1):
        u = (luma[m1] / 0.22)[:, None]
        out[m1] = shadow[m1] * (1.0 - u) + deep_mid[m1] * u
    if np.any(m2):
        u = ((luma[m2] - 0.22) / 0.32)[:, None]
        out[m2] = deep_mid[m2] * (1.0 - u) + vivid[m2] * u
    if np.any(m3):
        u = ((luma[m3] - 0.54) / 0.32)[:, None]
        out[m3] = vivid[m3] * (1.0 - u) + pastel[m3] * u
    if np.any(m4):
        u = ((luma[m4] - 0.86) / 0.14)[:, None]
        out[m4] = pastel[m4] * (1.0 - u) + white[m4] * u

    return np.clip(out, 0.0, 255.0)


def transform_rgba_canvas(
    im: Image.Image, scale: float = 1.0, offset_y: int = 0
) -> Image.Image:
    """Scale and vertically shift an RGBA image while preserving exact canvas dimensions."""
    if abs(scale - 1.0) < 1e-4 and offset_y == 0:
        return im
    w, h = im.size
    rgba = im.convert("RGBA")
    if abs(scale - 1.0) >= 1e-4:
        nw = max(1, int(round(w * scale)))
        nh = max(1, int(round(h * scale)))
        arr = np.array(rgba, dtype=np.float32)
        a = arr[:, :, 3:4] / 255.0
        premult = np.concatenate([arr[:, :, :3] * a, arr[:, :, 3:4]], axis=2)
        chs = [
            Image.fromarray(np.clip(premult[:, :, i], 0, 255).astype(np.uint8)).resize(
                (nw, nh), Image.LANCZOS
            )
            for i in range(4)
        ]
        a_up = np.array(chs[3], dtype=np.float32) / 255.0
        rgb_up = np.stack([np.array(c, dtype=np.float32) for c in chs[:3]], axis=2)
        scaled_arr = np.zeros((nh, nw, 4), dtype=np.uint8)
        valid = a_up > 0.004
        scaled_arr[valid, :3] = np.clip(
            rgb_up[valid] / np.maximum(a_up[valid, None], 1e-3), 0, 255
        ).astype(np.uint8)
        scaled_arr[:, :, 3] = np.clip(a_up * 255.0, 0, 255).astype(np.uint8)
        resized = Image.fromarray(scaled_arr, mode="RGBA")
    else:
        nw, nh = w, h
        resized = rgba

    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    paste_x = (w - nw) // 2
    paste_y = (h - nh) // 2 + offset_y
    canvas.alpha_composite(resized, (paste_x, paste_y))
    return canvas


def load_presets(palette_json: Optional[str]) -> Dict[str, Dict[str, object]]:
    """Load default 9 presets and optionally merge/override from a JSON file."""
    presets = dict(DEFAULT_9_PRESETS)
    if palette_json:
        with open(palette_json, "r", encoding="utf-8") as fh:
            custom = json.load(fh)
        for key, spec in custom.items():
            presets[key] = spec
    return presets


def recolor_image(
    src_im: Image.Image,
    preset_spec: Dict[str, object],
    preserve_alpha: bool = True,
) -> Image.Image:
    """Apply a preset palette or rainbow transform to an input image."""
    has_alpha = src_im.mode == "RGBA" and preserve_alpha
    if has_alpha:
        arr = np.array(src_im, dtype=np.float32)
        rgb = arr[:, :, :3]
        alpha = arr[:, :, 3]
    else:
        rgb = np.array(src_im.convert("RGB"), dtype=np.float32)
        alpha = None

    luma = compute_effective_luminance(rgb, alpha)
    if preset_spec.get("mode") == "rainbow":
        recolored_rgb = apply_rainbow_map(luma)
    else:
        stops = [(float(p), (int(c[0]), int(c[1]), int(c[2]))) for p, c in preset_spec["stops"]]
        recolored_rgb = apply_gradient_map(luma, stops)

    if has_alpha:
        out = np.zeros((rgb.shape[0], rgb.shape[1], 4), dtype=np.uint8)
        valid = alpha > 0
        out[valid, :3] = np.clip(recolored_rgb[valid], 0, 255).astype(np.uint8)
        out[:, :, 3] = np.clip(alpha, 0, 255).astype(np.uint8)
        return Image.fromarray(out, mode="RGBA")

    out_rgb = np.clip(recolored_rgb, 0, 255).astype(np.uint8)
    return Image.fromarray(out_rgb, mode="RGB")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Recolor a neutral Master Asset into pixel-locked POD color variants."
    )
    parser.add_argument("--input", required=True, help="Neutral master PNG path (RGBA or RGB)")
    parser.add_argument("--output-dir", required=True, help="Output directory for colorway PNGs")
    parser.add_argument(
        "--presets",
        default="all9",
        help="Comma-separated preset names or 'all9' (default: all9)",
    )
    parser.add_argument(
        "--palette-json",
        default=None,
        help="Optional JSON file defining custom or override gradient presets",
    )
    parser.add_argument(
        "--prefix",
        default="",
        help="Optional filename prefix (e.g. 'bg_' -> 'bg_1_gold.png')",
    )
    parser.add_argument(
        "--no-preserve-alpha",
        action="store_true",
        help="Flatten to RGB instead of keeping RGBA alpha channel",
    )
    parser.add_argument(
        "--scale",
        type=float,
        default=1.0,
        help="Optional uniform scale factor before recoloring (default: 1.0)",
    )
    parser.add_argument(
        "--offset-y",
        type=int,
        default=0,
        help="Optional vertical pixel shift before recoloring (default: 0)",
    )
    parser.add_argument(
        "--combine-over",
        default=None,
        help="Optional directory of matching back-layer PNGs to composite this foreground over",
    )
    parser.add_argument(
        "--combined-out",
        default=None,
        help="Output directory for composited back+front preview PNGs",
    )
    parser.add_argument(
        "--combined-size",
        type=parse_size,
        default=(1200, 1500),
        help="Output WxH for combined RGB previews (default: 1200x1500)",
    )
    parser.add_argument(
        "--combined-bg",
        type=parse_hex_color,
        default=(0, 0, 0),
        help="Background hex color for combined previews (default: #000000)",
    )
    parser.add_argument(
        "--manifest-out",
        default=None,
        help="Optional path to save generated variants manifest JSON",
    )
    args = parser.parse_args()

    all_presets = load_presets(args.palette_json)
    if args.presets.strip().lower() == "all9":
        selected_names = list(DEFAULT_9_PRESETS.keys())
    else:
        selected_names = [p.strip() for p in args.presets.split(",") if p.strip()]
    for name in selected_names:
        if name not in all_presets:
            raise KeyError(f"Unknown preset '{name}'. Available: {list(all_presets.keys())}")

    src_im = Image.open(args.input)
    if src_im.mode != "RGBA" and not args.no_preserve_alpha:
        # Leave RGB as RGB unless transform requested
        pass
    if abs(args.scale - 1.0) >= 1e-4 or args.offset_y != 0:
        src_im = transform_rgba_canvas(src_im, scale=args.scale, offset_y=args.offset_y)

    os.makedirs(args.output_dir, exist_ok=True)
    if args.combine_over and args.combined_out:
        os.makedirs(args.combined_out, exist_ok=True)

    manifest_entries: List[Dict[str, object]] = []
    preserve_alpha = not args.no_preserve_alpha

    for idx, name in enumerate(selected_names, start=1):
        spec = all_presets[name]
        filename = f"{args.prefix}{name}.png"
        out_path = os.path.join(args.output_dir, filename)
        variant_im = recolor_image(src_im, spec, preserve_alpha=preserve_alpha)
        variant_im.save(out_path, format="PNG", optimize=True)

        entry: Dict[str, object] = {
            "number": str(spec.get("number", idx)),
            "name": name,
            "label": str(spec.get("label", name)),
            "tint": str(spec.get("tint", "#FFFFFF")),
            "output_path": os.path.abspath(out_path).replace("\\", "/"),
        }

        if args.combine_over and args.combined_out:
            back_path = os.path.join(args.combine_over, filename)
            if not os.path.isfile(back_path):
                raise FileNotFoundError(f"Matching back layer not found: {back_path}")
            back_im = Image.open(back_path).convert("RGBA")
            fg_rgba = variant_im.convert("RGBA")
            if fg_rgba.size != back_im.size:
                fg_rgba = fg_rgba.resize(back_im.size, Image.LANCZOS)

            bg_r, bg_g, bg_b = args.combined_bg
            comp = Image.new("RGBA", back_im.size, (bg_r, bg_g, bg_b, 255))
            comp.alpha_composite(back_im, (0, 0))
            comp.alpha_composite(fg_rgba, (0, 0))
            comp_rgb = comp.convert("RGB")
            if args.combined_size and comp_rgb.size != args.combined_size:
                comp_rgb = comp_rgb.resize(args.combined_size, Image.LANCZOS)

            comb_path = os.path.join(args.combined_out, filename)
            comp_rgb.save(comb_path, format="PNG", optimize=True)
            entry["back_path"] = os.path.abspath(back_path).replace("\\", "/")
            entry["combined_path"] = os.path.abspath(comb_path).replace("\\", "/")

        manifest_entries.append(entry)
        print(f"Generated [{idx}/{len(selected_names)}] {filename}")

    if args.manifest_out:
        m_dir = os.path.dirname(os.path.abspath(args.manifest_out))
        if m_dir:
            os.makedirs(m_dir, exist_ok=True)
        with open(args.manifest_out, "w", encoding="utf-8") as fh:
            json.dump({"variants": manifest_entries}, fh, indent=2, ensure_ascii=False)
        print(f"Saved manifest: {args.manifest_out}")


if __name__ == "__main__":
    main()
