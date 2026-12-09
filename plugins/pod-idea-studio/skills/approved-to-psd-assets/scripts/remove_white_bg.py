"""Remove solid near-white background for DTG-ready RGBA PNG assets.

Uses connected-component border detection, optional interior-pocket removal
with preserve-box protection, 2px fringe anti-aliasing, white un-premultiplication
(to avoid halos on dark garments), and optional premultiplied LANCZOS resize.
"""

import argparse
import os
from typing import List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image


def parse_box(spec: str) -> Tuple[int, int, int, int]:
    """Parse 'x,y,w,h' string into integer bounding box tuple."""
    parts = [int(p.strip()) for p in spec.split(",")]
    if len(parts) != 4:
        raise argparse.ArgumentTypeError(f"Invalid box '{spec}', expected 'x,y,w,h'")
    return parts[0], parts[1], parts[2], parts[3]


def parse_size(spec: str) -> Tuple[int, int]:
    """Parse 'WxH' string into (width, height) tuple."""
    parts = spec.lower().split("x")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError(f"Invalid size '{spec}', expected 'WxH'")
    return int(parts[0].strip()), int(parts[1].strip())


def boxes_overlap(a: Tuple[int, int, int, int], b: Tuple[int, int, int, int]) -> bool:
    """Return True if two (x, y, w, h) bounding boxes intersect."""
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return (ax < bx + bw) and (ax + aw > bx) and (ay < by + bh) and (ay + ah > by)


def remove_white_background(
    src_path: str,
    threshold: int = 235,
    remove_interior: bool = False,
    preserve_boxes: Optional[List[Tuple[int, int, int, int]]] = None,
    resize_to: Optional[Tuple[int, int]] = None,
) -> Image.Image:
    """Convert an isolated near-white-background image into a clean RGBA PNG."""
    im = Image.open(src_path).convert("RGB")
    arr = np.array(im, dtype=np.uint8)
    h, w, _ = arr.shape

    near_white = (
        (arr[:, :, 0] > threshold)
        & (arr[:, :, 1] > threshold)
        & (arr[:, :, 2] > threshold)
    ).astype(np.uint8)
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(near_white, connectivity=8)

    # Seed background from any of the 4 image corners that are near-white.
    bg_labels = set()
    for cy, cx in ((0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1)):
        if near_white[cy, cx]:
            bg_labels.add(int(labels[cy, cx]))

    bg_mask = np.isin(labels, list(bg_labels)) if bg_labels else np.zeros((h, w), dtype=bool)

    if remove_interior:
        preserve_boxes = preserve_boxes or []
        for lbl in range(1, num_labels):
            if lbl in bg_labels:
                continue
            bx = int(stats[lbl, cv2.CC_STAT_LEFT])
            by = int(stats[lbl, cv2.CC_STAT_TOP])
            bw = int(stats[lbl, cv2.CC_STAT_WIDTH])
            bh = int(stats[lbl, cv2.CC_STAT_HEIGHT])
            if any(boxes_overlap((bx, by, bw, bh), pbox) for pbox in preserve_boxes):
                continue

            comp_mask = labels == lbl
            mean_rgb = arr[comp_mask].mean(axis=0)
            br_diff = abs(float(mean_rgb[2]) - float(mean_rgb[0]))
            if (mean_rgb.mean() > 243.0) and (br_diff < 5.5):
                bg_mask |= comp_mask

    # Build smooth anti-aliased alpha around bg_mask boundary (2px transition).
    alpha = np.where(bg_mask, 0.0, 1.0).astype(np.float32)
    kernel3 = np.ones((3, 3), np.uint8)
    dilated_bg = cv2.dilate(bg_mask.astype(np.uint8), kernel3, iterations=2) > 0
    fringe = dilated_bg & (~bg_mask)

    lum = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]).astype(np.float32)
    fringe_alpha = np.clip((250.0 - lum) / (250.0 - 110.0), 0.0, 1.0)
    sat_px = arr.max(axis=2).astype(np.float32) - arr.min(axis=2).astype(np.float32)
    apply_fade = fringe & (((lum > 165.0) & (sat_px < 65.0)) | (lum > 205.0))
    alpha[apply_fade] = np.minimum(alpha[apply_fade], fringe_alpha[apply_fade])

    # Un-premultiply semi-transparent edge pixels against pure white to prevent halos.
    rgb = arr.astype(np.float32)
    semi = (alpha > 0.01) & (alpha < 0.99)
    a_safe = np.maximum(alpha[semi], 0.08)[:, None]
    unmatted = (rgb[semi] - (1.0 - alpha[semi][:, None]) * 255.0) / a_safe
    rgb[semi] = np.clip(unmatted, 0.0, 255.0)
    rgb[alpha <= 0.01] = 0.0

    if resize_to and resize_to != (w, h):
        target_w, target_h = resize_to
        premult = np.zeros((h, w, 4), dtype=np.float32)
        premult[:, :, :3] = rgb * alpha[:, :, None]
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
        valid = a_up > 0.005
        out_rgba[valid, :3] = np.clip(
            rgb_up[valid] / np.maximum(a_up[valid, None], 1e-4), 0, 255
        ).astype(np.uint8)
        out_rgba[:, :, 3] = np.clip(a_up * 255.0, 0, 255).astype(np.uint8)
        return Image.fromarray(out_rgba, mode="RGBA")

    out_rgba = np.zeros((h, w, 4), dtype=np.uint8)
    out_rgba[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    out_rgba[:, :, 3] = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)
    return Image.fromarray(out_rgba, mode="RGBA")


def save_dark_verification(rgba_im: Image.Image, out_path: str) -> None:
    """Composite RGBA output over dark slate (#1E2430) to inspect edge cleanliness."""
    parent = os.path.dirname(os.path.abspath(out_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    bg = Image.new("RGBA", rgba_im.size, (30, 36, 48, 255))
    bg.alpha_composite(rgba_im, (0, 0))
    bg.convert("RGB").save(out_path, format="PNG")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Remove white background from Asset Mode PNG/JPG into DTG-ready RGBA PNG."
    )
    parser.add_argument("--input", required=True, help="Input image path")
    parser.add_argument("--output", required=True, help="Output RGBA PNG path")
    parser.add_argument(
        "--threshold",
        type=int,
        default=235,
        help="Near-white RGB channel threshold (default: 235)",
    )
    parser.add_argument(
        "--remove-interior",
        action="store_true",
        help="Also remove trapped pure-white interior pockets outside --preserve-box",
    )
    parser.add_argument(
        "--preserve-box",
        action="append",
        default=[],
        type=parse_box,
        help="Input-pixel bbox 'x,y,w,h' where interior white artwork must stay opaque (repeatable)",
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
        help="Optional path to save a dark-background edge-check preview PNG",
    )
    args = parser.parse_args()

    result = remove_white_background(
        src_path=args.input,
        threshold=args.threshold,
        remove_interior=args.remove_interior,
        preserve_boxes=args.preserve_box,
        resize_to=args.resize,
    )

    out_dir = os.path.dirname(os.path.abspath(args.output))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    result.save(args.output, format="PNG")
    print(f"Saved RGBA: {args.output} ({result.size[0]}x{result.size[1]})")

    if args.verify_dark:
        save_dark_verification(result, args.verify_dark)
        print(f"Saved dark check: {args.verify_dark}")


if __name__ == "__main__":
    main()
