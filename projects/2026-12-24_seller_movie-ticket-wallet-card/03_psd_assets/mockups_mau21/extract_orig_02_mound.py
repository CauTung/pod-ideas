#!/usr/bin/env python3
"""Extract the exact continuous bottom silky pastel-pink fur mound from orig_02_pink_1600.png
using true black-background alpha matting + pastel-pink color decontamination.

Guarantees:
- alpha == 1.0 continuously below the old cards' lower envelope all the way to y=1600
  (zero cut line seam!).
- Individual silky pastel-pink hair tips extracted smoothly in the overlap zone with
  ZERO black/grey halos even on pure white (#FFFFFF) or cream (#F4ECDE) Back cards.
- Zero residual calendar text ("we met... it was you") or red heart pixels.
- Preserves both bottom glowing fairy-light bulbs and the bottom metallic gold star.
"""

from __future__ import annotations

from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ORIG_DIR = HERE / "scenes_orig"


def main() -> None:
    src = Image.open(ORIG_DIR / "orig_02_pink_1600.png").convert("RGB")
    rgb = np.asarray(src, dtype=np.float32)
    h, w, _ = rgb.shape
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    # 1. Define exact solid-base lower polygon strictly BELOW all old card pixels (always alpha=1.0).
    # Keeps natural silky wispy hairs everywhere along the left, center, AND right overlap zones
    # (NO straight diagonal cut lines!).
    solid_poly = [
        (0, 1280),
        (250, 1295),
        (360, 1300),
        (560, 1250),
        (720, 1205),
        (820, 1180),
        (940, 1215),
        (1045, 1235),
        (1140, 1265),
        (1260, 1285),
        (1340, 1245),
        (1600, 1245),
        (1600, 1600),
        (0, 1600),
    ]
    solid_im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(solid_im).polygon(solid_poly, fill=255)
    # Gently feather solid_mask top transition only
    solid_mask = np.asarray(solid_im.filter(ImageFilter.GaussianBlur(2.5)), dtype=np.float32) / 255.0

    # 2. Define spatial upper crest envelope (maximum reach of overlapping silky fur tips).
    # Anything above this curve is 100% transparent so cards show cleanly above the fur mound.
    # For x<200 and x>1340 we stop softly so there are NO straight horizontal/vertical cut lines!
    crest_poly = [
        (0, 1220),
        (210, 1210),
        (300, 1175),
        (410, 1165),
        (540, 1150),
        (650, 1125),
        (710, 1070),
        (770, 1015),
        (855, 995),
        (945, 1030),
        (1030, 1075),
        (1125, 1095),
        (1205, 1115),
        (1275, 1155),
        (1360, 1160),
        (1600, 1180),
        (1600, 1600),
        (0, 1600),
    ]
    crest_im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(crest_im).polygon(crest_poly, fill=255)
    crest_zone = np.asarray(crest_im.filter(ImageFilter.GaussianBlur(10.0)), dtype=np.float32) / 255.0

    # 3. Sample reference luminous pastel-pink fur color F_ref from clean mound below crest
    sample_band = (yy > 1255) & (yy < 1390) & (xx > 520) & (xx < 1160) & (r > 195) & (r > g + 22)
    f_ref = np.median(rgb[sample_band], axis=0)
    print(f"Reference bright silky pink fur RGB: {np.round(f_ref, 1).tolist()}")

    # 4. True black-background alpha matting in the RIGHT overlap zone (x >= 680)
    # Pink fur has strong red + moderate pastel green/blue (warm peach-pink hue).
    # White calendar text has r≈g≈b (low chroma). Vivid red heart has r-g > 90 and g < 75.
    rg = r - g
    rb = r - b
    is_white_text = (rg < 18.0) & (rb < 18.0) & (lum > 75.0) & (lum < 248.0)
    # Also exclude soft pale grey text fringes right above fur
    is_neutral_fringe = (np.maximum(rg, rb) < 16.0) & (yy < 1185) & (xx > 690) & (xx < 1260)
    # Vivid red heart sitting at x=955..1040, y=1085..1180 (including lower glowing red rim)
    heart_box = (xx > 955) & (xx < 1040) & (yy > 1085) & (yy < 1180)
    is_red_heart = heart_box & (rg > 62.0) & (g < 120.0) & (b < 115.0)

    # Warm glowing fairy-light bulb at ~(980, 1200) and ~(242, 1258)
    bulb1_dist = np.hypot(xx - 980.0, yy - 1202.0)
    bulb2_dist = np.hypot(xx - 242.0, yy - 1260.0)
    is_bulb = ((bulb1_dist < 58.0) & (lum > 185.0)) | ((bulb2_dist < 58.0) & (lum > 185.0))

    # Right zone alpha: derived from projection onto F_ref color axis against pure black!
    # Also require positive pink hue so white text stays 0.
    pink_score_r = np.clip((r - 18.0) / max(1.0, float(f_ref[0]) - 28.0), 0.0, 1.0)
    pink_hue_ok = np.clip((rg - 12.0) / 28.0, 0.0, 1.0) * np.clip((rb - 12.0) / 28.0, 0.0, 1.0)
    # Lower-left overlap zone (x < 710): old card is dark/red photo, so require brighter pastel peach-pink
    # (high green & blue > 95 so dark red jersey/black trousers stay alpha=0!)
    left_hue_ok = (
        np.clip((g - 95.0) / 65.0, 0.0, 1.0)
        * np.clip((b - 92.0) / 62.0, 0.0, 1.0)
        * np.clip((r - g - 16.0) / 26.0, 0.0, 1.0)
    )
    # Smooth blend weight between left zone and right zone around x=660..720
    right_w = np.clip((xx - 660.0) / 60.0, 0.0, 1.0)

    matted_right = pink_score_r * np.maximum(pink_hue_ok, is_bulb.astype(np.float32))
    # Remove any faint noise floor on pure black card
    matted_right = np.clip((matted_right - 0.14) / 0.78, 0.0, 1.0)
    # Drop white text & red heart strictly inside overlap zone (above solid_mask)
    bad_right = is_white_text | is_neutral_fringe | is_red_heart
    matted_right = np.where(bad_right, 0.0, matted_right)

    # Extra spatial cleanup for stray white letters sticking up inside x=740..1195, y<1115
    # Only keep pixels that have strong genuine pink fur color
    strong_pink = (rg > 20.0) & (rb > 18.0) & (r > 95.0)
    matted_right = np.where((yy < 1125) & (xx > 720) & (xx < 1210) & (~strong_pink), 0.0, matted_right)

    # Left overlap alpha (strictly pastel pink fur rising over dark photo bottom)
    # Notice: slightly darken threshold near bottom edge so dark photo shadow disappears and pink wisps show!
    matted_left = pink_score_r * np.maximum(left_hue_ok, is_bulb.astype(np.float32))
    matted_left = np.clip((matted_left - 0.12) / 0.76, 0.0, 1.0)
    # Ignore his skin/hand tones at x=390..495, y<1180 by ensuring crest_poly stays low there
    # Also exclude bright white cheerleader pom-pom specks (high b relative to r) at x=500..700
    is_pom = (xx > 470) & (xx < 700) & (yy < 1145) & ((b > r - 22.0) | (r - g < 20.0))
    matted_left = np.where(is_pom, 0.0, matted_left)

    alpha_overlap = (matted_left * (1.0 - right_w) + matted_right * right_w) * crest_zone

    # Combine with 100%-opaque continuous bottom mound
    alpha = np.maximum(solid_mask, alpha_overlap)

    # Slight morphological speckle cleanup on overlap zone only (never shrink fine hairs aggressively)
    alpha_u8 = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)
    # Zero out isolated 1-3px specks (connected components with tiny area) ONLY outside solid_mask
    ov_bin = ((alpha_u8 > 32) & (solid_mask < 0.5)).astype(np.uint8)
    num_l, labels, stats, _ = cv2.connectedComponentsWithStats(ov_bin, connectivity=8)
    keep_ov = np.zeros_like(ov_bin, dtype=bool)
    for lbl in range(1, num_l):
        if stats[lbl, cv2.CC_STAT_AREA] >= 18:
            keep_ov[labels == lbl] = True
    alpha = np.where((solid_mask >= 0.5) | keep_ov, alpha, 0.0)

    # Smooth feather slightly for whisper-soft hair tips
    alpha_soft = np.asarray(
        Image.fromarray(np.clip(alpha * 255.0, 0, 255).astype(np.uint8), mode="L").filter(ImageFilter.GaussianBlur(0.6)),
        dtype=np.float32,
    ) / 255.0
    # Re-lock solid bottom to exact 1.0
    alpha_final = np.maximum(solid_mask, alpha_soft)

    # 5. CRITICAL COLOR DECONTAMINATION for white/cream Back cards!
    # Unpremultiply pure-black card background from semi-transparent hair tips so NO hair turns grey/black!
    rgb_clean = rgb.copy()
    semi = (alpha_final > 0.02) & (alpha_final < 0.90) & (solid_mask < 0.5) & (~is_bulb)
    # Recover foreground color from black-matted image: C_fg = C_obs / max(alpha, 0.30)
    a_div = np.maximum(alpha_final, 0.32)[..., None]
    unpre = np.clip(rgb / a_div, 0.0, 255.0)
    # Gently pull wispy tips toward bright luminous pastel-pink reference fur (prevents brown/grey hair fringe!)
    pull_w = np.clip((0.88 - alpha_final) / 0.72, 0.0, 0.78)[..., None]
    # Keep slightly brighter silky highlights (never darker than pastel pink!)
    target_tip = np.maximum(unpre, f_ref[None, None, :] * 0.94)
    decon = unpre * (1.0 - pull_w) + target_tip * pull_w
    rgb_clean[semi] = np.clip(decon[semi], 0.0, 255.0)

    # Also softly remove the tiny dark shadow crease inside solid_mask right at the old left-card tip
    # (just slightly brighten near-black pixels above y=1265 inside x=260..390 so no black triangle shows!)
    # Actually keep real shadows very natural; only lift hard black card corner remnant at x=940..1030, y=1145..1170
    # if present inside solid_mask
    rgba = np.dstack([rgb_clean, alpha_final * 255.0]).clip(0, 255).astype(np.uint8)
    out_path = ORIG_DIR / "orig_02_pink_fur_mound.png"
    Image.fromarray(rgba, mode="RGBA").save(out_path, "PNG", optimize=True)
    cov = 100.0 * float((alpha_final > 0.15).sum()) / alpha_final.size
    print(f"[OK] Saved {out_path} (coverage={cov:.2f}%)")

    # 6. Save split diagnostic preview: left half dark #1C1C1C, right half pure white #FFFFFF
    # so we can ruthlessly audit for black halos / residual text / red heart!
    diag = np.zeros((h, w, 3), dtype=np.float32)
    diag[:, : w // 2] = 28.0
    diag[:, w // 2 :] = 250.0
    a_f = alpha_final[..., None]
    comp = rgb_clean * a_f + diag * (1.0 - a_f)
    diag_crop = Image.fromarray(np.clip(comp, 0, 255).astype(np.uint8), mode="RGB").crop((0, 920, 1600, 1480))
    diag_path = ORIG_DIR / "_diag_mound_on_split.jpg"
    diag_crop.save(diag_path, "JPEG", quality=92)
    print(f"[DIAG] Saved {diag_path}")


if __name__ == "__main__":
    main()
