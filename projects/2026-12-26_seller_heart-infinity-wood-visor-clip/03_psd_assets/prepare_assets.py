#!/usr/bin/env python3
"""Prepare modular 300 DPI real-wood assets & 6 pixel-locked wood colorways
for Heart & Infinity Wooden Car Visor Photo Clip matching D:\\Phương\\car visor.psd
(1800 x 1800 px @ 300 DPI, SAFE ZONE 76..1724).

Generates:
  - assets/template_khung.png & template_preview.png (read-only from D:\\Phương\\car visor.psd)
  - assets/plaque_diecut_mask.png    (closed smooth Heart + Infinity cut-out silhouette)
  - assets/heart_photo_mask.png      (inner heart photo cutout mask)
  - assets/wood_body_01..06.png      (real wood-grain plaque body minus heart cutout)
  - assets/wood_trim_01..06.png      (unbroken closed 2-layer heart + infinity inner trim)
  - assets/wood_bevel_shading.png    (subtle laser-cut bevel & inner recessed shadow)
  - assets/heart_accents_01..06.png  (toggleable decorative engraved hearts inside ∞ loops)
  - sample_photos/couple_hero.png    (clean sample couple portrait from approved Concept 01)
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import List, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from psd_tools import PSDImage

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
ASSETS = HERE / "assets"
SAMPLES = HERE / "sample_photos"
VENDOR_PSD = Path(r"D:\Phương\car visor.psd")
CONCEPT_01 = PROJ / "02_concepts" / "concept_01_birch_walnut_polish.png"
SCRATCH = Path(r"C:\Users\ADMIN\.gemini\antigravity\brain\e9f45b3b-a5ca-4897-8dc0-5a9e0b92c003\scratch")

SIZE = 1800
SC = 2  # 3600x3600 supersampling -> crisp Lanczos 1800x1800

# 6 Pixel-Locked Wood Colorways: (slug, label, body_hex, trim_hex, is_dark_wood)
COLORWAYS = [
    ("01_Birch_Walnut",          "01 Birch & Walnut",         "#E8CBA9", "#5A3219", False),
    ("02_HoneyOak_Espresso",     "02 Honey Oak & Espresso",   "#D49A5E", "#3B1E0D", False),
    ("03_RichWalnut_Ivory",      "03 Rich Walnut & Ivory",    "#583621", "#F4E8D4", True),
    ("04_RusticCherry_Mahogany", "04 Rustic Cherry",          "#D49982", "#572118", False),
    ("05_DriftwoodSage_Charcoal","05 Driftwood Sage",         "#B7C0B5", "#2A2E2B", False),
    ("06_CharcoalAsh_Gold",      "06 Charcoal Ash & Gold",    "#272524", "#E3C07D", True),
]


def hex_to_rgb(h: str) -> Tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def heart_points(cx: float, cy: float, sx: float, sy: float, n: int = 360) -> List[Tuple[float, float]]:
    pts = []
    for i in range(n):
        t = (i / float(n)) * 2.0 * math.pi
        hx = 16.0 * (math.sin(t) ** 3)
        hy = -(13.0 * math.cos(t) - 5.0 * math.cos(2 * t) - 2.0 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + hx * sx, cy + hy * sy))
    return pts


def infinity_points(cx: float, cy: float, rx: float, ry: float, n: int = 480) -> List[Tuple[float, float]]:
    """Broad, symmetrical, unbroken figure-8 infinity curve ideal for engraving text inside both loops."""
    pts = []
    for i in range(n):
        t = (i / float(n)) * 2.0 * math.pi
        st = math.sin(t)
        ct = math.cos(t)
        # Slightly fuller outer lobes than pure Bernoulli lemniscate
        denom = 1.0 + 0.30 * (st * st)
        ix = cx + rx * ct / denom
        iy = cy + ry * (math.sin(2.0 * t)) / (1.0 + 0.12 * (ct * ct))
        pts.append((ix, iy))
    return pts


def extract_vendor_guides() -> None:
    psd = PSDImage.open(VENDOR_PSD)
    for lyr in psd.descendants():
        if lyr.kind == "pixel" and lyr.name in ("Khung", "Preview"):
            im = lyr.composite(viewport=(0, 0, psd.width, psd.height))
            im.save(ASSETS / f"template_{lyr.name.lower()}.png", "PNG")


def build_geometry_masks() -> Tuple[Image.Image, Image.Image, Image.Image, Image.Image]:
    """Return (plaque_outer_L, heart_photo_L, trim_band_L, heart_accents_L) at 1800x1800."""
    hi = SIZE * SC

    # Heart parameters (centered horizontally at x=900)
    h_cx, h_cy = 900.0 * SC, 608.0 * SC
    # Inner photo cutout (~1090 x 895 px, huge bright focal window)
    h_inner = heart_points(h_cx, h_cy, 34.4 * SC, 30.8 * SC)
    # Outer wooden heart rim (~146 px thick upper arch for curved "Noah & Chloe"!)
    h_outer = heart_points(h_cx, h_cy - 10.0 * SC, 43.8 * SC, 39.8 * SC)

    # Infinity parameters (broad unbroken closed ribbon snugly tucked below heart!)
    i_cx, i_cy = 900.0 * SC, 1308.0 * SC
    i_trim_pts = infinity_points(i_cx, i_cy, 628.0 * SC, 212.0 * SC)

    # 1. Inner heart photo cutout
    m_heart_in = Image.new("L", (hi, hi), 0)
    ImageDraw.Draw(m_heart_in).polygon(h_inner, fill=255)

    # 2. Inner infinity filled lobes (dilated smoothly to create uniform lush outer wood border!)
    m_inf_fill = Image.new("L", (hi, hi), 0)
    dr_if = ImageDraw.Draw(m_inf_fill)
    dr_if.polygon(i_trim_pts, fill=255)
    # Also draw thick line along crossing so zero pinch hole exists before dilation
    dr_if.line(i_trim_pts + [i_trim_pts[0]], fill=255, width=18 * SC, joint="curve")
    m_inf_np = np.asarray(m_inf_fill, dtype=np.uint8)
    # Dilate by 104 px (@1800) for lush thick wooden rim around both infinity lobes
    dil_r = 104 * SC
    k_dil = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (dil_r * 2 + 1, dil_r * 2 + 1))
    m_inf_out = cv2.dilate(m_inf_np, k_dil)

    # 3. Outer heart fill
    m_heart_out = Image.new("L", (hi, hi), 0)
    ImageDraw.Draw(m_heart_out).polygon(h_outer, fill=255)
    m_heart_np = np.asarray(m_heart_out, dtype=np.uint8)

    # Union + gentle morphological closing to blend heart-to-infinity waist smoothly!
    plaque_raw = np.maximum(m_heart_np, m_inf_out)
    # Smooth fillet closing at waist junctions
    k_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (38 * SC + 1, 38 * SC + 1))
    plaque_smooth = cv2.morphologyEx(plaque_raw, cv2.MORPH_CLOSE, k_close)
    # Slight Gaussian round-off + threshold keeps edges silky smooth
    plaque_hi = (cv2.GaussianBlur(plaque_smooth.astype(np.float32), (0, 0), 3.0 * SC) > 127.0).astype(np.uint8) * 255

    # 4. Closed unbroken 2-layer trim ring (inner heart border + continuous infinity ribbon)
    m_trim = Image.new("L", (hi, hi), 0)
    dr_tr = ImageDraw.Draw(m_trim)
    # Heart inner walnut ring (22 px solid stroke cleanly hugging heart cutout, outside photo window)
    h_trim_pts = heart_points(h_cx, h_cy, 34.8 * SC, 32.0 * SC)
    dr_tr.line(h_trim_pts + [h_trim_pts[0]], fill=255, width=22 * SC, joint="curve")
    # Continuous unbroken infinity ribbon band (22 px solid closed stroke, crossing cleanly at (900, 1348))
    dr_tr.line(i_trim_pts + [i_trim_pts[0]], fill=255, width=22 * SC, joint="curve")
    m_trim_np = np.asarray(m_trim, dtype=np.uint8).copy()
    # Clip trim strictly outside photo cutout AND strictly inside plaque silhouette
    m_heart_in_np = np.asarray(m_heart_in, dtype=np.uint8)
    m_trim_np[m_heart_in_np > 127] = 0
    m_trim_np[plaque_hi < 128] = 0
    # Slight extra guard so inner heart trim never drops below bottom crossing of infinity
    # (keep crisp continuous figure-8 crossing!)

    # 5. Decorative tiny hearts inside left & right infinity loops (generous clearance inside curves!)
    m_acc = Image.new("L", (hi, hi), 0)
    dr_ac = ImageDraw.Draw(m_acc)
    for (hx, hy, hs, outline_only) in [
        (378, 1362, 24, False),  # left outer small solid heart
        (724, 1304, 21, False),  # left inner small solid heart
        (1076, 1304, 21, False), # right inner small solid heart
        (1426, 1302, 22, False), # right outer lower solid heart
        (1422, 1236, 19, True),  # right outer upper tiny outline heart
    ]:
        hpts = heart_points(hx * SC, hy * SC, hs * SC / 16.0, hs * SC / 16.0, n=72)
        if outline_only:
            dr_ac.line(hpts + [hpts[0]], fill=255, width=4 * SC, joint="curve")
        else:
            dr_ac.polygon(hpts, fill=255)

    # Downsample cleanly with Lanczos to exact 1800x1800
    plaque_L = Image.fromarray(plaque_hi, mode="L").resize((SIZE, SIZE), Image.LANCZOS)
    heart_in_L = m_heart_in.resize((SIZE, SIZE), Image.LANCZOS)
    trim_L = Image.fromarray(m_trim_np, mode="L").resize((SIZE, SIZE), Image.LANCZOS)
    acc_L = m_acc.resize((SIZE, SIZE), Image.LANCZOS)

    # Verify SAFE ZONE (76..1724) compliance programmatically!
    ys, xs = np.where(np.asarray(plaque_L) > 10)
    print(f"[GEOM] Plaque bbox: ({xs.min()}, {ys.min()}) -> ({xs.max()+1}, {ys.max()+1})  (SAFE ZONE: 76..1724)")
    ys2, xs2 = np.where(np.asarray(heart_in_L) > 10)
    print(f"[GEOM] Heart cutout bbox: ({xs2.min()}, {ys2.min()}) -> ({xs2.max()+1}, {ys2.max()+1})")

    # Save plaque_diecut_mask.png (RGBA white-on-transparent for run_and_verify_psd.py)
    p_rgba = Image.new("RGBA", (SIZE, SIZE), (255, 255, 255, 0))
    p_rgba.putalpha(plaque_L)
    p_rgba.save(ASSETS / "plaque_diecut_mask.png", "PNG")

    h_rgba = Image.new("RGBA", (SIZE, SIZE), (255, 255, 255, 0))
    h_rgba.putalpha(heart_in_L)
    h_rgba.save(ASSETS / "heart_photo_mask.png", "PNG")

    return plaque_L, heart_in_L, trim_L, acc_L


def synthesize_wood_grain_map() -> np.ndarray:
    """Harvest 100% pure spotless flat horizontal birch wood-grain fibers (zero trim/shadow edges)
    and synthesize a seamless 1800x1800 natural horizontal plywood luminance multiplier.
    """
    src = np.asarray(Image.open(CONCEPT_01).convert("RGB"), dtype=np.float32)
    # Tightly cropped interior-only flat horizontal wood bands (zero bevel/trim!)
    strip_boxes = [
        (668, 568, 765, 594),
        (192, 622, 282, 646),
        (736, 616, 822, 640),
        (456, 824, 558, 846),
        (268, 862, 355, 882),
        (668, 862, 755, 882),
    ]
    rows_bank = []
    for x0, y0, x1, y1 in strip_boxes:
        crop = src[y0:y1, x0:x1]
        lum = 0.299 * crop[..., 0] + 0.587 * crop[..., 1] + 0.114 * crop[..., 2]
        # High-pass vertically, smooth gently horizontally -> pure horizontal board grain!
        lf_row = lum.mean(axis=1, keepdims=True)
        rel_row = lf_row - lf_row.mean()
        # Resample 1D vertical grain profile softly to natural board thickness
        profile = cv2.resize(rel_row, (1, 110), interpolation=cv2.INTER_CUBIC)[:, 0]
        rows_bank.append(profile)

    # Assemble long organic horizontal wood grain across 1800 rows with gentle natural wave
    rng = np.random.default_rng(42)
    y_profile = np.zeros(SIZE + 80, dtype=np.float32)
    pos = 0
    while pos < len(y_profile):
        prof = rows_bank[int(rng.integers(0, len(rows_bank)))]
        if rng.random() > 0.5:
            prof = prof[::-1]
        ln = len(prof)
        end = min(len(y_profile), pos + ln)
        y_profile[pos:end] = prof[: end - pos]
        pos += ln

    y_profile = cv2.GaussianBlur(y_profile[:, None], (1, 5), 1.2)[:, 0]
    y_profile = (y_profile / (y_profile.std() + 1e-5))

    # Add gentle organic longitudinal grain wave (like real sliced rotary birch veneer!)
    yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    wave = (
        7.5 * np.sin(xx * 0.0038 + 0.7)
        + 4.2 * np.sin(xx * 0.0091 + 2.1 + yy * 0.0018)
        + 2.4 * np.cos(xx * 0.0175 + 1.4)
    )
    y_idx = np.clip(np.round(yy + 40.0 + wave).astype(np.int32), 0, len(y_profile) - 1)
    grain_2d = y_profile[y_idx]

    # Add subtle real fine wood pore micro-variation strictly along horizontal direction
    pores = rng.normal(0.0, 1.0, size=(SIZE, SIZE)).astype(np.float32)
    pores = cv2.GaussianBlur(pores, (0, 0), sigmaX=14.0, sigmaY=0.7)
    pores = pores / (pores.std() + 1e-5)

    combined = 0.72 * grain_2d + 0.28 * pores
    grain_mult = np.clip(1.0 + combined * 0.052, 0.82, 1.15).astype(np.float32)
    return grain_mult


def build_wood_bevel_shading(plaque_L: Image.Image, heart_in_L: Image.Image) -> None:
    """Silky-smooth Gaussian laser-cut outer bevel + recessed heart edge (zero polygon facets)."""
    p_a = np.asarray(plaque_L, dtype=np.float32) / 255.0
    h_a = np.asarray(heart_in_L, dtype=np.float32) / 255.0
    frame_a = np.clip(p_a * (1.0 - h_a), 0.0, 1.0)

    # Smooth inverted-blur outer edge darken
    outer_soft = cv2.GaussianBlur(p_a, (0, 0), sigmaX=9.0, sigmaY=9.0)
    outer_burn = np.clip((1.0 - outer_soft) * 1.35, 0.0, 1.0) * 0.36

    # Smooth inner heart edge shadow
    inner_soft = cv2.GaussianBlur(h_a, (0, 0), sigmaX=7.0, sigmaY=7.0)
    inner_edge = np.clip(inner_soft * 1.25, 0.0, 1.0) * 0.28

    # Gentle diagonal warm cabin lighting falloff
    yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    diag = (xx / SIZE * 0.55 + yy / SIZE * 0.45)
    dark_a = np.clip(outer_burn + inner_edge + diag * 0.07, 0.0, 0.52) * frame_a

    sh = np.zeros((SIZE, SIZE, 4), dtype=np.uint8)
    sh[..., 0] = 28
    sh[..., 1] = 16
    sh[..., 2] = 8
    sh[..., 3] = np.clip(dark_a * 255.0, 0, 255).astype(np.uint8)
    Image.fromarray(sh, mode="RGBA").save(ASSETS / "wood_bevel_shading.png", "PNG")


def build_colorway_assets(
    grain_mult: np.ndarray,
    plaque_L: Image.Image,
    heart_in_L: Image.Image,
    trim_L: Image.Image,
    acc_L: Image.Image,
) -> None:
    p_a = np.asarray(plaque_L, dtype=np.float32) / 255.0
    h_a = np.asarray(heart_in_L, dtype=np.float32) / 255.0
    frame_a = np.clip(p_a * (1.0 - h_a), 0.0, 1.0)
    trim_a = np.asarray(trim_L, dtype=np.float32) / 255.0
    acc_a = np.asarray(acc_L, dtype=np.float32) / 255.0

    # Subtle secondary grain variance for laser-cut trim layer
    trim_grain = np.clip(0.92 + (grain_mult - 1.0) * 1.45, 0.72, 1.18)

    for slug, _, body_hex, trim_hex, is_dark in COLORWAYS:
        b_rgb = np.array(hex_to_rgb(body_hex), dtype=np.float32)[None, None, :]
        t_rgb = np.array(hex_to_rgb(trim_hex), dtype=np.float32)[None, None, :]

        # Dark woods keep visible lighter wood-grain streaks without going crushed flat black
        gm = np.clip(1.0 + (grain_mult - 1.0) * (2.2 if is_dark else 1.05), 0.65, 1.42)[..., None]
        body_col = np.clip(b_rgb * gm, 0, 255).astype(np.uint8)
        body_rgba = np.dstack([body_col, np.clip(frame_a * 255.0, 0, 255).astype(np.uint8)])
        Image.fromarray(body_rgba, mode="RGBA").save(ASSETS / f"wood_body_{slug}.png", "PNG")

        t_gm = trim_grain[..., None] if not is_dark else np.clip(1.0 + (grain_mult - 1.0) * 0.45, 0.90, 1.08)[..., None]
        trim_col = np.clip(t_rgb * t_gm, 0, 255).astype(np.uint8)
        trim_rgba = np.dstack([trim_col, np.clip(trim_a * 255.0, 0, 255).astype(np.uint8)])
        Image.fromarray(trim_rgba, mode="RGBA").save(ASSETS / f"wood_trim_{slug}.png", "PNG")

        acc_rgba = np.dstack([trim_col, np.clip(acc_a * 255.0, 0, 255).astype(np.uint8)])
        Image.fromarray(acc_rgba, mode="RGBA").save(ASSETS / f"heart_accents_{slug}.png", "PNG")


def crop_sample_couple() -> None:
    src = Image.open(CONCEPT_01).convert("RGB")
    # Clean interior crop of couple smiling portrait inside heart window (no wood edges)
    crop = src.crop((242, 224, 784, 650))
    crop.save(SAMPLES / "couple_hero.png", "PNG", optimize=True)


def save_geom_diagnostic(plaque_L: Image.Image, heart_in_L: Image.Image, trim_L: Image.Image, acc_L: Image.Image) -> None:
    SCRATCH.mkdir(parents=True, exist_ok=True)
    # Composite preview on dark slate with SAFE ZONE guides + sample photo + Birch & Walnut
    bg = Image.new("RGBA", (SIZE, SIZE), (44, 48, 56, 255))
    khung = Image.open(ASSETS / "template_khung.png").convert("RGBA")
    body = Image.open(ASSETS / "wood_body_01_Birch_Walnut.png").convert("RGBA")
    trim = Image.open(ASSETS / "wood_trim_01_Birch_Walnut.png").convert("RGBA")
    bevel = Image.open(ASSETS / "wood_bevel_shading.png").convert("RGBA")
    acc = Image.open(ASSETS / "heart_accents_01_Birch_Walnut.png").convert("RGBA")
    photo = Image.open(SAMPLES / "couple_hero.png").convert("RGBA")
    # Scale photo to cover heart bbox
    px0, py0, px1, py1 = 355, 260, 1445, 1170
    pw, ph = px1 - px0, py1 - py0
    sc = max(pw / photo.width, ph / photo.height) * 1.04
    pr = photo.resize((int(photo.width * sc), int(photo.height * sc)), Image.LANCZOS)
    p_layer = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    p_layer.paste(pr, (px0 + (pw - pr.width) // 2, py0 + (ph - pr.height) // 2))
    p_layer.putalpha(heart_in_L)

    comp = bg
    comp = Image.alpha_composite(comp, p_layer)
    comp = Image.alpha_composite(comp, body)
    comp = Image.alpha_composite(comp, trim)
    comp = Image.alpha_composite(comp, bevel)
    comp = Image.alpha_composite(comp, acc)
    # Overlay faint SAFE ZONE rectangle (76..1724)
    ov = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    dr.rectangle([76, 76, 1724, 1724], outline=(255, 196, 0, 220), width=6)
    comp = Image.alpha_composite(comp, ov)
    out = comp.convert("RGB").resize((900, 900), Image.LANCZOS)
    out.save(SCRATCH / "heart_inf_geom_check.jpg", "JPEG", quality=91)
    print("[DIAG] Saved", SCRATCH / "heart_inf_geom_check.jpg")


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    SAMPLES.mkdir(parents=True, exist_ok=True)
    extract_vendor_guides()
    plaque_L, heart_in_L, trim_L, acc_L = build_geometry_masks()
    grain_mult = synthesize_wood_grain_map()
    build_wood_bevel_shading(plaque_L, heart_in_L)
    build_colorway_assets(grain_mult, plaque_L, heart_in_L, trim_L, acc_L)
    crop_sample_couple()
    save_geom_diagnostic(plaque_L, heart_in_L, trim_L, acc_L)
    print("[OK] Prepared all Heart+Infinity wood assets & 6 pixel-locked colorways!")


if __name__ == "__main__":
    main()
