#!/usr/bin/env python3
"""Rebuild spotless real-fur clean background plates (v4) for Mẫu 21 sage mockups:
  - 01_sage
  - 03_sage_cozy
  - 04_sage_wallet

Two-stage pipeline:
  1. --prep    : Build 100% real-photo pure sage-fur donor bank (CIE-Lab matched),
                 generously expanded old-card + shadow removal masks, and
                 distractor-suppressed 2000x2000 donor canvases (no LEDs, wires,
                 stars, or pink wallet visible to Photoshop CAF).
  2. --compose : After Photoshop 2023 Content-Aware Fill produces
                 _tmp_pure_fur_<sid>_1600.png, composite untouched original
                 outer fur + intact LEDs/wires/stars + Scene 04 exact real
                 leather clasp tab & stitched wallet back onto spotless fur.

Zero synthetic/drawn fur: every fur pixel comes from real photographed sage fur.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import List, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ORIG_DIR = HERE / "scenes_orig"
SIZE = 1600
PAD = 200
CANVAS_SIZE = SIZE + 2 * PAD  # 2000


def load_rgb(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.uint8)


def save_rgb(arr: np.ndarray, path: Path) -> None:
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB").save(path, "PNG", optimize=True)


def save_gray(arr: np.ndarray, path: Path) -> None:
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="L").save(path, "PNG")


def lab_match(patch_rgb: np.ndarray, target_stats: Tuple[np.ndarray, np.ndarray]) -> np.ndarray:
    """Match a real fur patch in CIE-Lab (mean/std per channel) to target scene's pure fur."""
    p_lab = cv2.cvtColor(patch_rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    t_mean, t_std = target_stats
    out = np.empty_like(p_lab)
    for c in range(3):
        pm = float(p_lab[..., c].mean())
        ps = float(p_lab[..., c].std()) + 1e-5
        scale = np.clip(float(t_std[c]) / ps, 0.72, 1.32)
        out[..., c] = (p_lab[..., c] - pm) * scale + float(t_mean[c])
    out = np.clip(out, 0.0, 255.0).astype(np.uint8)
    return cv2.cvtColor(out, cv2.COLOR_LAB2RGB)


def compute_fur_stats(img_rgb: np.ndarray, boxes: List[Tuple[int, int, int, int]]) -> Tuple[np.ndarray, np.ndarray]:
    samples = []
    for x0, y0, x1, y1 in boxes:
        lab = cv2.cvtColor(img_rgb[y0:y1, x0:x1], cv2.COLOR_RGB2LAB).astype(np.float32)
        samples.append(lab.reshape(-1, 3))
    all_px = np.vstack(samples)
    return all_px.mean(axis=0), all_px.std(axis=0)


def build_fur_bank(imgs: dict[str, np.ndarray], target_sid: str, target_stats: Tuple[np.ndarray, np.ndarray]) -> List[np.ndarray]:
    """Curated 100% wire-free, LED-free, shadow-free sage fur patches from real photos."""
    raw_specs = [
        # (source_sid, x0, y0, x1, y1) — carefully verified pure sage fur from grids
        ("01_sage", 10, 40, 260, 400),
        ("01_sage", 110, 20, 460, 260),
        ("01_sage", 540, 20, 760, 200),
        ("01_sage", 1480, 140, 1595, 420),
        ("03_sage_cozy", 210, 0, 470, 220),
        ("03_sage_cozy", 660, 0, 880, 210),
        ("03_sage_cozy", 1360, 0, 1525, 250),
        ("03_sage_cozy", 460, 1435, 1080, 1600),
        ("04_sage_wallet", 260, 0, 660, 320),
        ("04_sage_wallet", 750, 0, 1050, 205),
        ("04_sage_wallet", 740, 1260, 1010, 1480),
        ("04_sage_wallet", 320, 120, 620, 430),
    ]
    patches: List[np.ndarray] = []
    for sid, x0, y0, x1, y1 in raw_specs:
        crop = imgs[sid][y0:y1, x0:x1]
        matched = lab_match(crop, target_stats) if sid != target_sid else crop.copy()
        # Weight target scene's own pure-fur patches 2x so strand length & tone match natively
        repeats = 2 if sid == target_sid else 1
        for _ in range(repeats):
            patches.append(matched)
            patches.append(np.ascontiguousarray(matched[:, ::-1]))
    return patches


def tile_fur_bed(h: int, w: int, bank: List[np.ndarray], seed: int) -> np.ndarray:
    """Create a seamless, full-contrast pure-fur bed using zero-derivative raised-cosine
    windows + variance-preserving weighted blending (eliminates both grid seams and blur).
    """
    rng = np.random.default_rng(seed)
    # Estimate target mean RGB from real bank patches for variance-preserving blend
    means = np.stack([p.astype(np.float32).mean(axis=(0, 1)) for p in bank], axis=0)
    mu = means.mean(axis=0)[None, None, :]

    acc = np.zeros((h, w, 3), dtype=np.float32)
    w_sum = np.zeros((h, w), dtype=np.float32)
    w2_sum = np.zeros((h, w), dtype=np.float32)

    step = 115
    for y in range(-80, h + 80, step):
        for x in range(-80, w + 80, step):
            p = bank[int(rng.integers(0, len(bank)))]
            ph, pw, _ = p.shape
            sc = float(rng.uniform(0.95, 1.25))
            nw = max(240, int(round(pw * sc)))
            nh = max(240, int(round(ph * sc)))
            pr = cv2.resize(p, (nw, nh), interpolation=cv2.INTER_CUBIC).astype(np.float32)
            # Squared Hanning window has zero value AND zero slope at every patch edge!
            wy = np.power(np.hanning(nh), 1.6)[:, None]
            wx = np.power(np.hanning(nw), 1.6)[None, :]
            win = (wy * wx).astype(np.float32)

            cx = x + int(rng.integers(-40, 41))
            cy = y + int(rng.integers(-40, 41))
            x0, y0 = cx - nw // 2, cy - nh // 2
            sx0 = max(0, -x0)
            sy0 = max(0, -y0)
            dx0 = max(0, x0)
            dy0 = max(0, y0)
            cw = min(nw - sx0, w - dx0)
            ch = min(nh - sy0, h - dy0)
            if cw > 0 and ch > 0:
                ws = win[sy0 : sy0 + ch, sx0 : sx0 + cw]
                dev = pr[sy0 : sy0 + ch, sx0 : sx0 + cw] - mu
                acc[dy0 : dy0 + ch, dx0 : dx0 + cw] += dev * ws[..., None]
                w_sum[dy0 : dy0 + ch, dx0 : dx0 + cw] += ws
                w2_sum[dy0 : dy0 + ch, dx0 : dx0 + cw] += ws * ws

    # Variance-preserving normalization keeps individual plush hairs crisp!
    denom = np.sqrt(np.maximum(w2_sum, 1e-4))[..., None]
    low = acc / np.maximum(w_sum, 1e-4)[..., None]
    out = mu + 0.55 * low + 0.45 * (acc / denom)
    return np.clip(out, 0, 255).astype(np.uint8)


def dilate_mask(mask_u8: np.ndarray, px: int) -> np.ndarray:
    if px <= 0:
        return mask_u8
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (px * 2 + 1, px * 2 + 1))
    return cv2.dilate(mask_u8, k)


def poly_mask(size: int, polys: List[List[Tuple[int, int]]]) -> np.ndarray:
    im = Image.new("L", (size, size), 0)
    dr = ImageDraw.Draw(im)
    for poly in polys:
        dr.polygon(poly, fill=255)
    return np.asarray(im, dtype=np.uint8)


def ellipse_mask(size: int, ellipses: List[Tuple[int, int, int, int]]) -> np.ndarray:
    im = Image.new("L", (size, size), 0)
    dr = ImageDraw.Draw(im)
    for box in ellipses:
        dr.ellipse(box, fill=255)
    return np.asarray(im, dtype=np.uint8)


def build_remove_and_protect_masks(sid: str) -> Tuple[np.ndarray, np.ndarray]:
    """Return (remove_mask_1600, protect_mask_1600) as uint8 0/255."""
    if sid == "01_sage":
        left_card = [(66, 538), (548, 416), (842, 1142), (350, 1318)]
        right_card = [(985, 292), (1488, 424), (1245, 1178), (758, 1020)]
        raw_cards = poly_mask(SIZE, [left_card, right_card])
        remove = dilate_mask(raw_cards, 40)
        # Remove faint stray cut wire stubs directly above/right of right card only
        stubs = poly_mask(SIZE, [
            [(985, 260), (1470, 390), (1440, 445), (960, 325)],
            [(1450, 470), (1530, 470), (1470, 680), (1410, 680)],
        ])
        remove = np.maximum(remove, stubs)

        # Protect intact gold/bronze stars (right star trimmed +12 px right so zero white sliver clings)
        protect = poly_mask(SIZE, [
            [(725, 575), (842, 575), (842, 688), (725, 688)],          # center bronze star
            [(1372, 728), (1465, 742), (1450, 868), (1368, 855)],      # right gold star (clean outer)
            [(62, 1002), (222, 1002), (222, 1142), (62, 1142)],        # mid-left gold star
            [(762, 1228), (922, 1228), (922, 1368), (762, 1368)],      # bottom-center gold star
        ])
        protect = np.maximum(protect, ellipse_mask(SIZE, [
            (585, 315, 700, 455),    # upper-mid-left glowing bulb
            (855, 262, 965, 385),    # upper-mid glowing bulb
            (1225, 275, 1338, 385),  # upper-right glowing bulb
            (1315, 1125, 1450, 1255),# lower-right glowing bulb
        ]))
        remove[protect > 127] = 0
        return remove, protect

    if sid == "03_sage_cozy":
        left_card = [(42, 405), (682, 310), (888, 1280), (228, 1398)]
        right_card = [(892, 292), (1510, 388), (1320, 1350), (795, 1268)]
        raw_cards = poly_mask(SIZE, [left_card, right_card])
        remove = dilate_mask(raw_cards, 52)
        # Bridge the dark V-shaped shadow slit between the two old vertical cards + extras
        extras = poly_mask(SIZE, [
            [(730, 380), (875, 380), (875, 650), (730, 650)],          # center-top dark V-slit
            [(1220, 1285), (1440, 1285), (1440, 1465), (1220, 1465)],  # chopped yellow half-star
            [(565, 195), (645, 195), (645, 355), (565, 355)],          # hanging top-left white wire stub
            [(955, 295), (1030, 295), (1030, 470), (955, 470)],        # hanging top-mid white wire stub
        ])
        remove = np.maximum(remove, extras)
        remove = np.maximum(remove, ellipse_mask(SIZE, [(185, 1340, 320, 1460)]))

        protect = ellipse_mask(SIZE, [
            (515, 45, 635, 195),      # top-left bright LED
            (910, 185, 1015, 288),    # top-mid bright LED
            (1185, 215, 1300, 335),   # top-right bright LED
            (0, 745, 65, 880),        # far-left LED
            (0, 1365, 125, 1510),     # bottom-left LED
            (1485, 1185, 1600, 1350), # bottom-right LED
        ])
        remove[protect > 127] = 0
        return remove, protect

    if sid == "04_sage_wallet":
        left_card = [(38, 478), (642, 512), (590, 1412), (0, 1398)]
        right_zone = [
            (805, 195), (1440, 220), (1450, 460), (1185, 1175),
            (1080, 1220), (930, 1185), (725, 1150), (725, 560), (805, 540),
        ]
        # Bridge the narrow dark vertical shadow crevice between old left & right cards
        center_bridge = [(580, 480), (820, 480), (790, 1220), (540, 1340)]
        raw_cards = poly_mask(SIZE, [left_card, right_zone, center_bridge])
        remove = dilate_mask(raw_cards, 44)
        remove[1435:, :] = 0
        remove[445:1420, 0:60] = 255

        protect = ellipse_mask(SIZE, [
            (132, 315, 232, 412),     # upper-left LED
            (1122, 135, 1230, 240),   # top-mid-right LED
            (1405, 35, 1515, 150),    # top-right LED
            (95, 1420, 215, 1525),    # bottom-left LED
            (605, 1445, 725, 1555),   # bottom-center LED
        ])
        remove[protect > 127] = 0
        return remove, protect

    raise ValueError(f"Unknown scene id: {sid}")


def detect_non_fur_distractors(sid: str, img_rgb: np.ndarray) -> np.ndarray:
    """Detect every bright LED, shiny copper wire, metallic star, and (for Scene 04)
    entire blush-pink leather wallet so Photoshop CAF ONLY samples pure sage fur.
    """
    h, w, _ = img_rgb.shape
    hsv = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2HSV)
    # Warm/saturated non-sage pixels (gold stars, LEDs, warm wires, peach skin, leather wallet)
    # Sage fur has Hue ~ 55..105 (OpenCV 0..179 scale), moderate/low Saturation (< 65), mid Value (55..215)
    hue = hsv[..., 0]
    sat = hsv[..., 1]
    val = hsv[..., 2]

    not_sage_hue = ((hue < 42) | (hue > 112)) & (sat > 40)
    very_bright = val > 224  # glowing LED cores + specular wire glints
    very_dark = val < 42     # deep star/card shadow holes
    high_sat = sat > 75      # gold stars, orange LED halo, warm copper

    distractors = (not_sage_hue | very_bright | very_dark | high_sat).astype(np.uint8) * 255
    # Dilate generously so LED glow halos & bright wire glints are completely suppressed
    distractors = dilate_mask(distractors, 14)

    # Also mask out known wire / star / wallet regions explicitly for 100% purity
    if sid == "01_sage":
        # Stars & bulb clusters
        explicit = ellipse_mask(SIZE, [
            (1340, 35, 1485, 185),
            (55, 995, 230, 1150),
            (755, 1215, 930, 1375),
            (715, 560, 855, 700),
            (1325, 715, 1475, 875),
            (85, 1495, 235, 1600),
            (565, 1500, 695, 1600),
            (1385, 1495, 1545, 1600),
        ])
        distractors = np.maximum(distractors, explicit)
    elif sid == "03_sage_cozy":
        explicit = ellipse_mask(SIZE, [
            (500, 20, 650, 235),
            (885, 150, 1045, 310),
            (1165, 180, 1330, 360),
            (0, 720, 100, 910),
            (0, 1320, 175, 1560),
            (1450, 1140, 1600, 1400),
        ])
        distractors = np.maximum(distractors, explicit)
    elif sid == "04_sage_wallet":
        # Suppress ENTIRE blush-pink leather wallet + round clasp tab + D-ring during CAF!
        wallet_all = poly_mask(SIZE, [
            [(660, 200), (1600, 0), (1600, 1600), (920, 1600), (920, 1220), (700, 560), (660, 420)],
        ])
        distractors = np.maximum(distractors, wallet_all)
        # Suppress bottom fairy-light string zone
        distractors[1415:, :] = 255
        # Suppress upper-left LED
        distractors = np.maximum(distractors, ellipse_mask(SIZE, [(100, 275, 270, 455)]))

    return distractors


def extract_04_wallet_pieces(orig_04: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Return (clasp_tab_rgba, wallet_body_rgba) from 100% untouched orig_04_sage_wallet_1600.png.

    Strictly excludes ALL old couple photo pixels (white sliver right of clasp tab AND
    boy's hair / arm / blue shirt left of stitched pocket lip!).
    """
    h, w, _ = orig_04.shape
    scale = 2

    # 1. Round blush-pink leather clasp tab — trimmed inside x=808..815 so ZERO white card sliver!
    tab_poly = [
        (812, 250), (784, 252), (748, 266), (714, 302), (694, 350),
        (691, 405), (704, 454), (734, 496), (772, 526), (806, 544),
        (812, 536), (812, 250),
    ]
    tm = Image.new("L", (w * scale, h * scale), 0)
    ImageDraw.Draw(tm).polygon([(x * scale, y * scale) for x, y in tab_poly], fill=255)
    tab_a = cv2.GaussianBlur(np.asarray(tm.resize((w, h), Image.LANCZOS), dtype=np.float32), (0, 0), 0.9)
    tab_rgba = np.dstack([orig_04, np.clip(tab_a, 0, 255).astype(np.uint8)])

    # 2. Untouched front stitched leather flap + silver snap (already pixel-trimmed right of lip!)
    flap_orig = np.asarray(Image.open(ORIG_DIR / "orig_04_wallet_flap.png").convert("RGBA"), dtype=np.float32)

    # 3. 100% UNTOUCHED real leather pieces ONLY (zero fake wedges, zero top horizontal cut!):
    #    - Lower-left stitched rounded leather corner + silver D-ring (y >= 1122)
    #    - Front stitched leather flap + silver snap (orig_04_wallet_flap.png)
    corners_poly_list = [
        [
            (1162, 1122), (974, 1122), (972, 1152), (980, 1192), (1012, 1222),
            (1078, 1264), (1066, 1300), (1076, 1350), (1112, 1384),
            (1158, 1390), (1196, 1366), (1216, 1335),
            (1360, 1418), (1599, 1528), (1600, 1528), (1600, 1122),
        ],
    ]
    cm = Image.new("L", (w * scale, h * scale), 0)
    dr_cm = ImageDraw.Draw(cm)
    for poly in corners_poly_list:
        dr_cm.polygon([(x * scale, y * scale) for x, y in poly], fill=255)
    corners_a = cv2.GaussianBlur(np.asarray(cm.resize((w, h), Image.LANCZOS), dtype=np.float32), (0, 0), 0.9) / 255.0

    body_rgb = orig_04.astype(np.float32).copy()
    fa = flap_orig[..., 3:4] / 255.0
    out_a = np.maximum(corners_a, fa[..., 0])

    # Guard upper-right spine (y < 235, left of front flap) to blush-pink leather only
    hsv_u = cv2.cvtColor(orig_04, cv2.COLOR_RGB2HSV)
    is_pink = ((hsv_u[..., 0] <= 24) | (hsv_u[..., 0] >= 158)) & (hsv_u[..., 1] <= 110) & (hsv_u[..., 2] >= 150)
    guard = np.ones((h, w), dtype=np.float32)
    guard[:235, :] = cv2.GaussianBlur(is_pink[:235, :].astype(np.float32), (0, 0), 1.0)
    guard = np.maximum(guard, (fa[..., 0] > 0.5).astype(np.float32))
    out_a = out_a * guard

    # Restore 100% untouched front stitched leather flap + silver snap on top
    body_rgb = body_rgb * (1.0 - fa) + flap_orig[..., :3] * fa

    body_rgba = np.dstack([np.clip(body_rgb, 0, 255), np.clip(out_a * 255.0, 0, 255)]).astype(np.uint8)
    return tab_rgba, body_rgba


def do_prep() -> None:
    imgs = {
        sid: load_rgb(ORIG_DIR / f"orig_{sid}_1600.png")
        for sid in ("01_sage", "03_sage_cozy", "04_sage_wallet")
    }
    stats_boxes = {
        "01_sage": [(10, 40, 260, 400), (110, 20, 460, 260), (540, 20, 760, 200)],
        "03_sage_cozy": [(210, 0, 470, 220), (660, 0, 880, 210), (1360, 0, 1525, 250), (460, 1435, 1080, 1600)],
        "04_sage_wallet": [(260, 0, 660, 320), (750, 0, 1050, 205), (740, 1260, 1010, 1480)],
    }

    for idx, sid in enumerate(("01_sage", "03_sage_cozy", "04_sage_wallet"), start=1):
        img = imgs[sid]
        t_stats = compute_fur_stats(img, stats_boxes[sid])
        bank = build_fur_bank(imgs, sid, t_stats)
        bed_2000 = tile_fur_bed(CANVAS_SIZE, CANVAS_SIZE, bank, seed=100 + idx * 17)

        remove_1600, protect_1600 = build_remove_and_protect_masks(sid)
        distractors_1600 = detect_non_fur_distractors(sid, img)

        # Save exact removal & protect masks for --compose stage
        save_gray(remove_1600, ORIG_DIR / f"_tmp_remove_mask_{sid}_1600.png")
        save_gray(protect_1600, ORIG_DIR / f"_tmp_protect_mask_{sid}_1600.png")

        # Build 2000x2000 donor canvas:
        # Start with pure sage-fur bed everywhere (gives Photoshop 200 px pure-fur padding on all sides!)
        donor_2000 = bed_2000.copy()
        # Keep ONLY untouched pure sage fur from the target photo (outside remove_mask AND outside distractors)
        pure_fur_zone = (remove_1600 < 128) & (distractors_1600 < 128)
        pure_a = cv2.GaussianBlur(pure_fur_zone.astype(np.float32), (0, 0), sigmaX=7.0, sigmaY=7.0)[..., None]
        roi = donor_2000[PAD : PAD + SIZE, PAD : PAD + SIZE].astype(np.float32)
        roi = roi * (1.0 - pure_a) + img.astype(np.float32) * pure_a
        donor_2000[PAD : PAD + SIZE, PAD : PAD + SIZE] = np.clip(roi, 0, 255).astype(np.uint8)

        # Pad the CAF fill mask onto 2000x2000 (fill ONLY remove_1600; distractors outside are already pure fur!)
        mask_2000 = np.zeros((CANVAS_SIZE, CANVAS_SIZE), dtype=np.uint8)
        mask_2000[PAD : PAD + SIZE, PAD : PAD + SIZE] = remove_1600

        save_rgb(donor_2000, ORIG_DIR / f"_tmp_donor_{sid}_2000.png")
        save_gray(mask_2000, ORIG_DIR / f"_tmp_mask_{sid}_2000.png")

        # Diagnostic preview: donor canvas with red translucent mask overlay
        diag = donor_2000.astype(np.float32).copy()
        sel = mask_2000 > 127
        diag[sel] = diag[sel] * 0.55 + np.array([255.0, 20.0, 70.0], dtype=np.float32) * 0.45
        diag_im = Image.fromarray(np.clip(diag, 0, 255).astype(np.uint8), mode="RGB").resize((800, 800), Image.LANCZOS)
        diag_im.save(ORIG_DIR / f"_diag_donor_{sid}.jpg", "JPEG", quality=90)
        print(f"[PREP OK] {sid}: pure_fur_keep={pure_fur_zone.mean()*100:.1f}%, remove={((remove_1600>127).mean()*100):.1f}%")


def match_low_freq_illumination(bed_rgb: np.ndarray, orig_rgb: np.ndarray, pure_mask: np.ndarray, sigma: float = 220.0) -> np.ndarray:
    """Transfer ONLY global smooth lighting gradient (sigma=220) from pure mid-tone
    surround fur onto bed so zero dark card-shadow silhouette ever leaks into the fill!
    """
    lum = 0.299 * orig_rgb[..., 0] + 0.587 * orig_rgb[..., 1] + 0.114 * orig_rgb[..., 2]
    clean_m = (pure_mask & (lum > 110.0) & (lum < 210.0)).astype(np.float32)
    denom_o = np.maximum(cv2.GaussianBlur(clean_m, (0, 0), sigmaX=sigma, sigmaY=sigma), 1e-3)[..., None]
    orig_lf = cv2.GaussianBlur(orig_rgb * clean_m[..., None], (0, 0), sigmaX=sigma, sigmaY=sigma) / denom_o
    bed_lf = cv2.GaussianBlur(bed_rgb, (0, 0), sigmaX=sigma, sigmaY=sigma)
    shift = np.clip((orig_lf - bed_lf) * 0.55, -22.0, 22.0)
    return np.clip(bed_rgb + shift, 0.0, 255.0)


def do_compose() -> None:
    """Option A: Composite directly from seamless variance-preserving real-photo pure-fur bed
    with low-frequency local illumination matching (zero Photoshop CAF rectangular tile seams!).
    """
    imgs = {
        sid: load_rgb(ORIG_DIR / f"orig_{sid}_1600.png")
        for sid in ("01_sage", "03_sage_cozy", "04_sage_wallet")
    }
    stats_boxes = {
        "01_sage": [(10, 40, 260, 400), (110, 20, 460, 260), (540, 20, 760, 200)],
        "03_sage_cozy": [(210, 0, 470, 220), (660, 0, 880, 210), (1360, 0, 1525, 250), (460, 1435, 1080, 1600)],
        "04_sage_wallet": [(260, 0, 660, 320), (750, 0, 1050, 205), (740, 1260, 1010, 1480)],
    }

    for idx, sid in enumerate(("01_sage", "03_sage_cozy", "04_sage_wallet"), start=1):
        img = imgs[sid]
        orig = img.astype(np.float32)
        t_stats = compute_fur_stats(img, stats_boxes[sid])
        bank = build_fur_bank(imgs, sid, t_stats)
        bed = tile_fur_bed(SIZE, SIZE, bank, seed=200 + idx * 31).astype(np.float32)

        remove_u8, protect_u8 = build_remove_and_protect_masks(sid)
        distractors_u8 = detect_non_fur_distractors(sid, img)
        pure_fur_zone = (remove_u8 < 128) & (distractors_u8 < 128)

        bed_lit = match_low_freq_illumination(bed, orig, pure_fur_zone, sigma=220.0)

        remove = remove_u8.astype(np.float32) / 255.0
        protect = protect_u8.astype(np.float32) / 255.0

        # Wide smooth 16..18 px Gaussian feather across fur-to-fur boundaries
        blend_a = cv2.GaussianBlur(remove, (0, 0), sigmaX=17.0, sigmaY=17.0)
        prot_soft = cv2.GaussianBlur(protect, (0, 0), sigmaX=2.5, sigmaY=2.5)
        blend_a = np.clip(blend_a * (1.0 - prot_soft), 0.0, 1.0)

        out = orig * (1.0 - blend_a[..., None]) + bed_lit * blend_a[..., None]

        if sid == "04_sage_wallet":
            tab_rgba, body_rgba = extract_04_wallet_pieces(img)
            tab_a = tab_rgba[..., 3:4].astype(np.float32) / 255.0
            body_a = body_rgba[..., 3:4].astype(np.float32) / 255.0
            comb_leather = np.maximum(tab_a[..., 0], body_a[..., 0])
            sh = cv2.GaussianBlur(
                cv2.warpAffine(comb_leather, np.float32([[1, 0, -5], [0, 1, 7]]), (SIZE, SIZE)),
                (0, 0), sigmaX=7.0, sigmaY=7.0,
            )[..., None]
            out = out * (1.0 - sh * 0.28)
            out = out * (1.0 - tab_a) + tab_rgba[..., :3].astype(np.float32) * tab_a
            out = out * (1.0 - body_a) + body_rgba[..., :3].astype(np.float32) * body_a

        out_path = ORIG_DIR / f"orig_{sid}_clean_bg_v4.png"
        save_rgb(out, out_path)
        print(f"[COMPOSE OK] Saved {out_path.name} ({out_path.stat().st_size / (1024*1024):.2f} MB)")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--compose", action="store_true", help="Composite v4 clean plates after Photoshop CAF")
    args = parser.parse_args()
    if args.compose:
        do_compose()
    else:
        do_prep()


if __name__ == "__main__":
    main()
