"""Remove solid near-black background from glowing Asset Mode images for DTG printing.

Uses Screen-to-Alpha luminance un-premultiplication with a configurable black floor
cutoff, gamma alpha curve, optional border fade, premultiplied LANCZOS resizing,
and dark-background edge verification preview.
"""

import argparse
import os
from typing import Optional, Tuple

import numpy as np
from PIL import Image


def parse_size(spec: str) -> Tuple[int, int]:
    """Parse 'WxH' string into (width, height) tuple."""
    parts = spec.lower().split("x")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError(f"Invalid size '{spec}', expected 'WxH'")
    return int(parts[0].strip()), int(parts[1].strip())


def apply_border_fade(alpha: np.ndarray, edge_fade: float) -> np.ndarray:
    """Smoothly fade alpha to zero within the outermost fraction of image edges."""
    if edge_fade <= 0.0:
        return alpha
    h, w = alpha.shape
    mx = max(1.0, edge_fade * w)
    my = max(1.0, edge_fade * h)
    xs = np.arange(w, dtype=np.float32)
    ys = np.arange(h, dtype=np.float32)
    wx = np.minimum(np.minimum(xs / mx, (w - 1.0 - xs) / mx), 1.0)
    wy = np.minimum(np.minimum(ys / my, (h - 1.0 - ys) / my), 1.0)
    mask = np.clip(wy[:, None] * wx[None, :], 0.0, 1.0)
    # Smoothstep for invisible falloff near border
    mask = mask * mask * (3.0 - 2.0 * mask)
    return alpha * mask


def remove_black_background(
    src_path: str,
    black_floor: int = 12,
    gamma: float = 0.88,
    edge_fade: float = 0.02,
    resize_to: Optional[Tuple[int, int]] = None,
) -> Image.Image:
    """Convert a glowing/luminous artwork on pure black into a clean DTG-ready RGBA PNG."""
    im = Image.open(src_path).convert("RGB")
    rgb = np.array(im, dtype=np.float32)
    h, w, _ = rgb.shape

    max_c = rgb.max(axis=2) / 255.0
    floor = float(np.clip(black_floor, 0, 250)) / 255.0
    denom = max(1.0 - floor, 1e-4)

    norm = np.clip((max_c - floor) / denom, 0.0, 1.0)
    alpha = np.power(norm, max(gamma, 0.05)).astype(np.float32)
    alpha = apply_border_fade(alpha, edge_fade)
    alpha[alpha <= 0.004] = 0.0

    # Un-premultiply color against pure black (rgb_obs = alpha * rgb_true).
    rgb_out = np.zeros_like(rgb)
    valid = alpha > 0.004
    a_safe = np.maximum(alpha[valid], 1e-3)[:, None]
    rgb_out[valid] = np.clip(rgb[valid] / a_safe, 0.0, 255.0)

    if resize_to and resize_to != (w, h):
        target_w, target_h = resize_to
        premult = np.zeros((h, w, 4), dtype=np.float32)
        premult[:, :, :3] = rgb_out * alpha[:, :, None]
        premult[:, :, 3] = alpha * 255.0

        channels = [
            Image.fromarray(np.clip(premult[:, :, idx], 0, 255).astype(np.uint8)).resize(
                (target_w, target_h), Image.LANCZOS
            )
            for idx in range(4)
        ]
        a_up = np.array(channels[3], dtype=np.float32) / 255.0
        rgb_up = np.stack([np.array(ch, dtype=np.float32) for ch in channels[:3]], axis=2)

        out_rgba = np.zeros((target_h, target_w, 4), dtype=np.uint8)
        up_valid = a_up > 0.004
        out_rgba[up_valid, :3] = np.clip(
            rgb_up[up_valid] / np.maximum(a_up[up_valid, None], 1e-3), 0, 255
        ).astype(np.uint8)
        out_rgba[:, :, 3] = np.clip(a_up * 255.0, 0, 255).astype(np.uint8)
        return Image.fromarray(out_rgba, mode="RGBA")

    out_rgba = np.zeros((h, w, 4), dtype=np.uint8)
    out_rgba[:, :, :3] = np.clip(rgb_out, 0, 255).astype(np.uint8)
    out_rgba[:, :, 3] = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)
    return Image.fromarray(out_rgba, mode="RGBA")


def save_dark_verification(rgba_im: Image.Image, out_path: str) -> None:
    """Save side-by-side preview over pure black (#000000) and dark slate (#1E2430)."""
    parent = os.path.dirname(os.path.abspath(out_path))
    if parent:
        os.makedirs(parent, exist_ok=True)

    w, h = rgba_im.size
    panel_h = min(1250, h)
    panel_w = max(1, int(round(w * (panel_h / float(h)))))
    scaled = rgba_im.resize((panel_w, panel_h), Image.LANCZOS) if (panel_w, panel_h) != (w, h) else rgba_im

    left = Image.new("RGBA", (panel_w, panel_h), (0, 0, 0, 255))
    left.alpha_composite(scaled, (0, 0))

    right = Image.new("RGBA", (panel_w, panel_h), (30, 36, 48, 255))
    right.alpha_composite(scaled, (0, 0))

    canvas = Image.new("RGB", (panel_w * 2 + 4, panel_h), (51, 65, 85))
    canvas.paste(left.convert("RGB"), (0, 0))
    canvas.paste(right.convert("RGB"), (panel_w + 4, 0))
    canvas.save(out_path, format="PNG", optimize=True)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Remove solid near-black background from Asset Mode PNG/JPG into DTG-ready RGBA PNG."
    )
    parser.add_argument("--input", required=True, help="Input image path")
    parser.add_argument("--output", required=True, help="Output RGBA PNG path")
    parser.add_argument(
        "--black-floor",
        type=int,
        default=12,
        help="Max channel value strictly mapped to alpha=0 (default: 12)",
    )
    parser.add_argument(
        "--gamma",
        type=float,
        default=0.88,
        help="Alpha shaping gamma (<1 boosts soft glow opacity on dark shirts, default: 0.88)",
    )
    parser.add_argument(
        "--edge-fade",
        type=float,
        default=0.02,
        help="Fraction of border width/height to smoothly fade to transparent (0 disables, default: 0.02)",
    )
    parser.add_argument(
        "--resize",
        type=parse_size,
        default=None,
        help="Optional output resize 'WxH' (e.g. 2000x2500) using premultiplied LANCZOS",
    )
    parser.add_argument(
        "--verify-dark",
        default=None,
        help="Optional path to save side-by-side #000000 and #1E2430 edge-check preview PNG",
    )
    args = parser.parse_args()

    result = remove_black_background(
        src_path=args.input,
        black_floor=args.black_floor,
        gamma=args.gamma,
        edge_fade=args.edge_fade,
        resize_to=args.resize,
    )

    out_dir = os.path.dirname(os.path.abspath(args.output))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    result.save(args.output, format="PNG", optimize=True)
    print(f"Saved RGBA: {args.output} ({result.size[0]}x{result.size[1]})")

    if args.verify_dark:
        save_dark_verification(result, args.verify_dark)
        print(f"Saved dark check: {args.verify_dark}")


if __name__ == "__main__":
    main()
