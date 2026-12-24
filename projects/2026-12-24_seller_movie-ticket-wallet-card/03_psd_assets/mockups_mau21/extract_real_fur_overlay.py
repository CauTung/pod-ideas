#!/usr/bin/env python3
"""Extract 100% real photographed foreground fur/fleece/wire RGBA overlays by diffing
an edited img2img mockup against its exact clean composite base plate.

Also verifies alignment (max shift check) and optionally updates the clean scene backdrop
outside the card masks so ALL bg1..bg3 renders share identical ultra-real lighting, shadows,
and overlapping photographed fur tufts while keeping 100% pixel-sharp untouched card photos & text!
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image, ImageFilter

OUT_SIZE = 1600


def compute_diff_shift(clean_rgb: np.ndarray, edited_rgb: np.ndarray, mask: np.ndarray, max_shift: int = 8) -> Tuple[int, int]:
    """Quick integer translation search (dx, dy) maximizing edge alignment inside card mask."""
    # Use grayscale Sobel-like gradient magnitude around card borders
    c_l = clean_rgb.mean(axis=2)
    e_l = edited_rgb.mean(axis=2)
    ys, xs = np.where(mask > 128)
    y0, y1 = max(10, int(ys.min()) - 12), min(OUT_SIZE - 10, int(ys.max()) + 12)
    x0, x1 = max(10, int(xs.min()) - 12), min(OUT_SIZE - 10, int(xs.max()) + 12)

    # Downsample 2x for instant alignment
    cs = c_l[y0:y1:2, x0:x1:2]
    es = e_l[y0:y1:2, x0:x1:2]
    best = (0, 0)
    best_err = float("inf")
    h, w = cs.shape
    r = max_shift // 2
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            c_sub = cs[r : h - r, r : w - r]
            e_sub = es[r + dy : h - r + dy, r + dx : w - r + dx]
            err = float(np.median(np.abs(c_sub - e_sub)))
            if err < best_err:
                best_err = err
                best = (dx * 2, dy * 2)
    return best


def shift_image(im: Image.Image, dx: int, dy: int) -> Image.Image:
    if dx == 0 and dy == 0:
        return im
    # Shift edited image by (-dx, -dy) to match clean
    canvas = Image.new(im.mode, im.size, (0, 0, 0) if im.mode == "RGB" else (0, 0, 0, 0))
    canvas.paste(im, (-dx, -dy))
    return canvas


def _bottom_rim_mask(m_u8: np.ndarray, band_px: int, text_safe_side: str | None = None, text_safe_px: int = 34) -> np.ndarray:
    """Restrict extraction strictly to each card's bottom rim band.

    Zeros out the top edge and upper vertical edges so 1-2px alignment shifts never
    create thin dark sliver artifacts on card borders.
    """
    h, w = m_u8.shape
    opaque = m_u8 > 128
    col_has = opaque.any(axis=0)
    if not col_has.any():
        return np.zeros((h, w), dtype=np.float32)

    xs_valid = np.where(col_has)[0]
    x_min, x_max = int(xs_valid[0]), int(xs_valid[-1])
    x_mid = (x_min + x_max) * 0.5

    rev_idx = h - 1 - np.argmax(opaque[::-1, :], axis=0)
    bottom_y = np.where(col_has, rev_idx, -1)

    ys = np.arange(h)[:, None]
    xs = np.arange(w)[None, :]
    by = bottom_y[None, :]

    # Per-column max height from the bottom edge
    max_h = np.full((1, w), float(band_px), dtype=np.float32)
    if text_safe_side == "right":
        # Protect lower-right couple names on Front card
        max_h = np.where(xs > x_mid, float(text_safe_px), max_h)
    elif text_safe_side == "left":
        # Protect lower-left "since 06.21.2019" on Back card
        max_h = np.where(xs < x_mid, float(text_safe_px), max_h)

    # Also taper slightly near far left/right corners (avoid vertical side slivers)
    edge_dist = np.minimum(xs - x_min, x_max - xs).astype(np.float32)
    corner_taper = np.clip(edge_dist / 24.0, 0.0, 1.0)
    allowed_h = max_h * corner_taper

    in_band = (
        (by >= 0)
        & (ys >= by - allowed_h)
        & (ys <= by + 10)
        & (edge_dist >= 6)
    )
    mask = in_band.astype(np.float32)
    # Feather top boundary gently while keeping bottom anchored
    m_img = Image.fromarray((mask * 255.0).astype(np.uint8), mode="L").filter(ImageFilter.GaussianBlur(2.0))
    return np.asarray(m_img, dtype=np.float32) / 255.0


def _clean_alpha_speckles(a_np: np.ndarray) -> np.ndarray:
    """Drop isolated 1-2px lines/dots using morphological opening while preserving real fur tufts."""
    u8 = np.clip(a_np * 255.0, 0, 255).astype(np.uint8)
    support = (u8 > 55).astype(np.uint8) * 255
    s_img = Image.fromarray(support, mode="L")
    opened = s_img.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(9))
    keep = np.asarray(opened.filter(ImageFilter.GaussianBlur(1.0)), dtype=np.float32) / 255.0
    return a_np * keep


def clean_existing_overlay(
    overlay_path: Path,
    front_mask_path: Path,
    back_mask_path: Path,
    out_overlay_path: Path,
    rim_band_px: int = 125,
    back_only: bool = False,
) -> None:
    """Re-clamp an existing RGBA fur overlay strictly to bottom rim bands and drop edge slivers."""
    ov = Image.open(overlay_path).convert("RGBA").resize((OUT_SIZE, OUT_SIZE), Image.LANCZOS)
    mf = np.asarray(Image.open(front_mask_path).convert("L").resize((OUT_SIZE, OUT_SIZE), Image.LANCZOS))
    mb = np.asarray(Image.open(back_mask_path).convert("L").resize((OUT_SIZE, OUT_SIZE), Image.LANCZOS))

    rim_b = _bottom_rim_mask(mb, rim_band_px, text_safe_side="left", text_safe_px=34)
    if back_only:
        search_zone = rim_b
        keep_union = mb
    else:
        rim_f = _bottom_rim_mask(mf, rim_band_px, text_safe_side="right", text_safe_px=34)
        # Prevent front-card band from overwriting overlapping back card
        rim_f = rim_f * (1.0 - (mb > 128).astype(np.float32))
        search_zone = np.clip(np.maximum(rim_f, rim_b), 0.0, 1.0)
        keep_union = np.maximum(mf, mb)

    arr = np.asarray(ov, dtype=np.float32)
    a_np = (arr[..., 3] / 255.0) * search_zone
    a_np = _clean_alpha_speckles(a_np)
    keep_zone = np.asarray(Image.fromarray(keep_union, mode="L").filter(ImageFilter.MaxFilter(11)), dtype=np.float32) / 255.0
    a_np *= keep_zone

    arr[..., 3] = np.clip(a_np * 255.0, 0, 255)
    out = Image.fromarray(arr.astype(np.uint8), mode="RGBA")
    out_overlay_path.parent.mkdir(parents=True, exist_ok=True)
    out.save(out_overlay_path, "PNG", optimize=True)
    cov_pct = 100.0 * float((a_np > 0.25).sum()) / a_np.size
    print(f"[CLEAN] Saved {out_overlay_path.name} (coverage={cov_pct:.2f}%)")


def extract_overlay(
    clean_path: Path,
    edited_path: Path,
    front_mask_path: Path,
    back_mask_path: Path,
    out_overlay_path: Path,
    kind: str = "pink_fur",
    rim_band_px: int = 125,
    replace_backdrop_path: Path | None = None,
    back_only: bool = False,
) -> None:
    clean_im = Image.open(clean_path).convert("RGB").resize((OUT_SIZE, OUT_SIZE), Image.LANCZOS)
    edited_im = Image.open(edited_path).convert("RGB").resize((OUT_SIZE, OUT_SIZE), Image.LANCZOS)
    mf = np.asarray(Image.open(front_mask_path).convert("L").resize((OUT_SIZE, OUT_SIZE), Image.LANCZOS))
    mb = np.asarray(Image.open(back_mask_path).convert("L").resize((OUT_SIZE, OUT_SIZE), Image.LANCZOS))
    card_union = mb if back_only else np.maximum(mf, mb)

    clean_np = np.asarray(clean_im, dtype=np.float32)
    edited_np = np.asarray(edited_im, dtype=np.float32)

    dx, dy = compute_diff_shift(clean_np, edited_np, card_union, max_shift=12)
    print(f"[ALIGN] {out_overlay_path.name}: detected shift dx={dx}, dy={dy}")
    if abs(dx) > 0 or abs(dy) > 0:
        edited_im = shift_image(edited_im, dx, dy)
        edited_np = np.asarray(edited_im, dtype=np.float32)

    # Restrict extraction strictly to each card's BOTTOM rim band (prevents top/side 2px edge slivers!)
    rim_b = _bottom_rim_mask(mb, rim_band_px, text_safe_side="left", text_safe_px=34)
    if back_only:
        search_zone = rim_b
    else:
        rim_f = _bottom_rim_mask(mf, rim_band_px, text_safe_side="right", text_safe_px=34)
        rim_f = rim_f * (1.0 - (mb > 128).astype(np.float32))
        search_zone = np.clip(np.maximum(rim_f, rim_b), 0.0, 1.0)

    # Pixel difference between edited and clean inside search zone
    diff = np.linalg.norm(edited_np - clean_np, axis=2)

    # Chroma gate tailored to genuine photographed fur/fleece (plus bright warm fairy light bulbs!)
    r, g, b = edited_np[..., 0], edited_np[..., 1], edited_np[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    if kind == "pink_fur":
        # Genuine coral-pink fur OR warm amber fairy-light/wire touching rim
        is_fur = (r > b + 16.0) & (r > g + 6.0) & (r > 70.0) & (diff > 20.0)
        is_glow = (lum > 205.0) & (r > b + 20.0) & (diff > 28.0)
        raw_alpha = np.clip((diff - 18.0) / 48.0, 0.0, 1.0) * (is_fur | is_glow).astype(np.float32)
        on_light = (clean_np.mean(axis=2) > 195.0)
        raw_alpha = np.where(on_light & (diff < 28.0), 0.0, raw_alpha)
    else:
        # sage_fleece: muted sage green-grey curly/wavy plush tufts + warm fairy bulbs
        is_sage = (g >= r - 12.0) & (g >= b - 6.0) & (np.abs(r - b) < 46.0) & (diff > 20.0)
        is_glow = (lum > 205.0) & (r > b + 20.0) & (diff > 28.0)
        raw_alpha = np.clip((diff - 18.0) / 46.0, 0.0, 1.0) * (is_sage | is_glow).astype(np.float32)

    # Combine with bottom rim search zone and remove speckles / thin edge slivers
    alpha_f = raw_alpha * search_zone
    alpha_img = Image.fromarray(np.clip(alpha_f * 255.0, 0, 255).astype(np.uint8), mode="L")
    alpha_clean = alpha_img.filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(0.8))

    a_np = np.asarray(alpha_clean, dtype=np.float32) / 255.0
    a_np = np.clip((a_np - 0.14) / 0.62, 0.0, 1.0)
    a_np = _clean_alpha_speckles(a_np)
    keep_zone = np.asarray(Image.fromarray(card_union, mode="L").filter(ImageFilter.MaxFilter(11)), dtype=np.float32) / 255.0
    a_np *= keep_zone

    rgba = edited_im.convert("RGBA")
    rgba.putalpha(Image.fromarray(np.clip(a_np * 255.0, 0, 255).astype(np.uint8), mode="L"))
    out_overlay_path.parent.mkdir(parents=True, exist_ok=True)
    rgba.save(out_overlay_path, "PNG", optimize=True)
    cov_pct = 100.0 * float((a_np > 0.25).sum()) / a_np.size
    print(f"[OK] Saved {out_overlay_path.name} (coverage={cov_pct:.2f}%)")

    if replace_backdrop_path is not None:
        bg_keep = 1.0 - np.asarray(Image.fromarray(card_union, mode="L").filter(ImageFilter.GaussianBlur(4.0)), dtype=np.float32) / 255.0
        base_bg = np.asarray(Image.open(replace_backdrop_path).convert("RGB").resize((OUT_SIZE, OUT_SIZE), Image.LANCZOS), dtype=np.float32)
        blended = edited_np * bg_keep[..., None] + base_bg * (1.0 - bg_keep[..., None])
        Image.fromarray(np.clip(blended, 0, 255).astype(np.uint8), mode="RGB").save(replace_backdrop_path, quality=95)
        print(f"[BG] Updated outer backdrop {replace_backdrop_path.name}")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--clean", type=Path, default=None)
    p.add_argument("--edited", type=Path, default=None)
    p.add_argument("--clean-existing", type=Path, default=None)
    p.add_argument("--front-mask", type=Path, required=True)
    p.add_argument("--back-mask", type=Path, required=True)
    p.add_argument("--out-overlay", type=Path, required=True)
    p.add_argument("--kind", choices=("pink_fur", "sage_fleece"), default="sage_fleece")
    p.add_argument("--rim-band", type=int, default=125)
    p.add_argument("--replace-backdrop", type=Path, default=None)
    p.add_argument("--back-only", action="store_true")
    args = p.parse_args()
    if args.clean_existing is not None:
        clean_existing_overlay(
            args.clean_existing,
            args.front_mask,
            args.back_mask,
            args.out_overlay,
            rim_band_px=args.rim_band,
            back_only=args.back_only,
        )
        return
    if args.clean is None or args.edited is None:
        p.error("--clean and --edited are required unless --clean-existing is specified")
    extract_overlay(
        args.clean,
        args.edited,
        args.front_mask,
        args.back_mask,
        args.out_overlay,
        kind=args.kind,
        rim_band_px=args.rim_band,
        replace_backdrop_path=args.replace_backdrop,
        back_only=args.back_only,
    )


if __name__ == "__main__":
    main()
