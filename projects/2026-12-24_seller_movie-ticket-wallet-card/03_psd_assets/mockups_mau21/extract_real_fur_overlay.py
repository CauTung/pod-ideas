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


def extract_overlay(
    clean_path: Path,
    edited_path: Path,
    front_mask_path: Path,
    back_mask_path: Path,
    out_overlay_path: Path,
    kind: str = "pink_fur",
    rim_band_px: int = 125,
    replace_backdrop_path: Path | None = None,
) -> None:
    clean_im = Image.open(clean_path).convert("RGB").resize((OUT_SIZE, OUT_SIZE), Image.LANCZOS)
    edited_im = Image.open(edited_path).convert("RGB").resize((OUT_SIZE, OUT_SIZE), Image.LANCZOS)
    mf = np.asarray(Image.open(front_mask_path).convert("L").resize((OUT_SIZE, OUT_SIZE), Image.LANCZOS))
    mb = np.asarray(Image.open(back_mask_path).convert("L").resize((OUT_SIZE, OUT_SIZE), Image.LANCZOS))
    card_union = np.maximum(mf, mb)

    clean_np = np.asarray(clean_im, dtype=np.float32)
    edited_np = np.asarray(edited_im, dtype=np.float32)

    dx, dy = compute_diff_shift(clean_np, edited_np, card_union, max_shift=12)
    print(f"[ALIGN] {out_overlay_path.name}: detected shift dx={dx}, dy={dy}")
    if abs(dx) > 0 or abs(dy) > 0:
        edited_im = shift_image(edited_im, dx, dy)
        edited_np = np.asarray(edited_im, dtype=np.float32)

    # Restrict extraction strictly to the OUTER RIM BAND around BOTH cards (keeps text/faces 100% untouched!)
    card_bin = (card_union > 128).astype(np.float32)
    # Build per-card safe rim band: pixels within `rim_band_px` of card outer boundary
    def rim_mask_for(m_u8: np.ndarray, band_px: int) -> np.ndarray:
        m_img = Image.fromarray(m_u8, mode="L")
        # Distance-like inward erosion using MinFilter iterations
        eroded = m_img
        # fast approximate erosion
        steps = max(1, band_px // 12)
        for _ in range(steps):
            eroded = eroded.filter(ImageFilter.MinFilter(25))
        inner = np.asarray(eroded, dtype=np.float32) / 255.0
        outer = np.asarray(m_img, dtype=np.float32) / 255.0
        rim = np.clip(outer - inner, 0.0, 1.0)
        return rim

    rim_f = rim_mask_for(mf, rim_band_px)
    rim_b = rim_mask_for(mb, rim_band_px)
    # Also keep a small outer zone (12 px) outside card border so fur roots merge seamlessly into blanket
    outer_dil = np.asarray(Image.fromarray(card_union, mode="L").filter(ImageFilter.MaxFilter(25)), dtype=np.float32) / 255.0
    outer_ring = np.clip(outer_dil - card_bin, 0.0, 1.0)
    search_zone = np.clip(np.maximum(np.maximum(rim_f, rim_b), outer_ring), 0.0, 1.0)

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
        # Extra clean check: ignore faint differences on cream/silver back card where diff is low
        on_light = (clean_np.mean(axis=2) > 195.0)
        raw_alpha = np.where(on_light & (diff < 28.0), 0.0, raw_alpha)
        # Ignore photo-zone skin tones on Front card unless strong coral shift / near bottom edge
        ys = np.arange(OUT_SIZE)[:, None]
        # Keep only bottom/left/right rim of front card, exclude upper half of front card
        mf_ys = np.where(mf > 128)[0]
        front_safe_y = int(mf_ys.min() + (mf_ys.max() - mf_ys.min()) * 0.58)
        front_lower_only = (ys >= front_safe_y) | (mf == 0)
        raw_alpha = np.where(front_lower_only | (mb > 128), raw_alpha, 0.0)
        # Specifically prevent any fur bleed onto the exact top card text box ("JAMES & SOPHIA" etc.)
        # Right half of front card (x > 550) should only allow very bottom 35 px edge + right corner wires
        rim_f_tight = rim_mask_for(mf, 42)
        xs = np.arange(OUT_SIZE)[None, :]
        # Only restrict right-stub region inside front card (not back card!)
        in_front_stub = (mf > 128) & (mb == 0) & (xs > 540)
        raw_alpha = np.where(in_front_stub, raw_alpha * rim_f_tight, raw_alpha)
    else:
        # sage_fleece: muted sage green-grey curly tufts (g >= r - 6, g >= b - 4) + warm fairy bulbs
        is_sage = (g >= r - 10.0) & (g >= b - 4.0) & (np.abs(r - b) < 42.0) & (diff > 22.0)
        is_glow = (lum > 205.0) & (r > b + 20.0) & (diff > 28.0)
        raw_alpha = np.clip((diff - 20.0) / 48.0, 0.0, 1.0) * (is_sage | is_glow).astype(np.float32)
        ys = np.arange(OUT_SIZE)[:, None]
        mf_ys = np.where(mf > 128)[0]
        front_safe_y = int(mf_ys.min() + (mf_ys.max() - mf_ys.min()) * 0.62)
        raw_alpha = np.where((ys >= front_safe_y) | (mf == 0) | (mb > 128), raw_alpha, 0.0)

    # Combine with search zone and gently smooth speckles
    alpha_f = raw_alpha * search_zone
    # Keep outer ring seamless where edited backdrop might sit directly behind card border
    alpha_img = Image.fromarray(np.clip(alpha_f * 255.0, 0, 255).astype(np.uint8), mode="L")
    # Remove tiny 1px noise, soften edges slightly for seamless photo merge
    alpha_clean = alpha_img.filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(0.8))

    # Boost opacity slightly in solid fur core so tufts cover card edge cleanly (no ghost transparency)
    a_np = np.asarray(alpha_clean, dtype=np.float32) / 255.0
    a_np = np.clip((a_np - 0.14) / 0.62, 0.0, 1.0)
    # Only keep pixels genuinely inside card union (or within 6px root) so we don't overwrite unrelated bg
    keep_zone = np.asarray(Image.fromarray(card_union, mode="L").filter(ImageFilter.MaxFilter(13)), dtype=np.float32) / 255.0
    a_np *= keep_zone

    rgba = edited_im.convert("RGBA")
    rgba.putalpha(Image.fromarray(np.clip(a_np * 255.0, 0, 255).astype(np.uint8), mode="L"))
    out_overlay_path.parent.mkdir(parents=True, exist_ok=True)
    rgba.save(out_overlay_path, "PNG", optimize=True)
    cov_pct = 100.0 * float((a_np > 0.25).sum()) / a_np.size
    print(f"[OK] Saved {out_overlay_path.name} (coverage={cov_pct:.2f}%)")

    if replace_backdrop_path is not None:
        # Build clean updated backdrop strictly outside the cards (keeping original backdrop inside cards just in case)
        bg_keep = 1.0 - np.asarray(Image.fromarray(card_union, mode="L").filter(ImageFilter.GaussianBlur(4.0)), dtype=np.float32) / 255.0
        # Load existing base backdrop to preserve interior shadow/texture
        base_bg = np.asarray(Image.open(replace_backdrop_path).convert("RGB").resize((OUT_SIZE, OUT_SIZE), Image.LANCZOS), dtype=np.float32)
        blended = edited_np * bg_keep[..., None] + base_bg * (1.0 - bg_keep[..., None])
        # Save as PNG/JPG next to target
        Image.fromarray(np.clip(blended, 0, 255).astype(np.uint8), mode="RGB").save(replace_backdrop_path, quality=95)
        print(f"[BG] Updated outer backdrop {replace_backdrop_path.name}")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--clean", type=Path, required=True)
    p.add_argument("--edited", type=Path, required=True)
    p.add_argument("--front-mask", type=Path, required=True)
    p.add_argument("--back-mask", type=Path, required=True)
    p.add_argument("--out-overlay", type=Path, required=True)
    p.add_argument("--kind", choices=("pink_fur", "sage_fleece"), required=True)
    p.add_argument("--rim-band", type=int, default=125)
    p.add_argument("--replace-backdrop", type=Path, default=None)
    args = p.parse_args()
    extract_overlay(
        args.clean,
        args.edited,
        args.front_mask,
        args.back_mask,
        args.out_overlay,
        kind=args.kind,
        rim_band_px=args.rim_band,
        replace_backdrop_path=args.replace_backdrop,
    )


if __name__ == "__main__":
    main()
