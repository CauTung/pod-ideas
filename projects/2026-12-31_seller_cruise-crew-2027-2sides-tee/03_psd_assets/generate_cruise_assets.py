"""Generate 300-DPI parametric RGBA nautical frames & circular masked interior scenes
for Cruise Crew 2027 Concept 02 (Vintage Coastal Porthole Emblem) on 4500x5100 px canvas.

Zero AI calls. Strictly uses PIL.Image + numpy (Unicode-safe on Windows).
Outputs exact pixel-locked Light & Dark frames so Light.psd and Dark.psd share 0.00 px drift.
"""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(r"D:\Tài Liệu\pod-ideas\projects\2026-12-31_seller_cruise-crew-2027-2sides-tee")
RAW_DIR = ROOT / "03_psd_assets" / "raw"
ASSETS_DIR = ROOT / "03_psd_assets" / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)


def extract_circular_scene(raw_path: Path, out_size: int, mask_inset_px: int, inset_frac: float = 0.018) -> Image.Image:
    """Auto-detects circular non-white artwork inside a square Asset Mode PNG,
    crops cleanly inside its border, resizes LANCZOS, and applies a 4x SS circular alpha mask."""
    im = Image.open(raw_path).convert("RGB")
    arr = np.array(im)
    # Non-white foreground detection
    dist = np.max(255 - arr, axis=2)
    ys, xs = np.where(dist > 22)
    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    # Force square centered on detected disc
    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0
    side = max(x1 - x0, y1 - y0) * (1.0 - 2.0 * inset_frac)
    half = side / 2.0
    crop = im.crop((int(round(cx - half)), int(round(cy - half)), int(round(cx + half)), int(round(cy + half))))
    resized = crop.resize((out_size, out_size), Image.Resampling.LANCZOS).convert("RGBA")

    # 4x supersampled crisp circular mask
    ss = 4
    ms = out_size * ss
    m = Image.new("L", (ms, ms), 0)
    md = ImageDraw.Draw(m)
    pad = mask_inset_px * ss
    md.ellipse([pad, pad, ms - pad, ms - pad], fill=255)
    alpha = m.resize((out_size, out_size), Image.Resampling.LANCZOS)
    resized.putalpha(alpha)
    return resized


def draw_porthole_and_ribbons(is_dark_tee: bool) -> Image.Image:
    """3560 x 2240 px RGBA frame centered at (1780, 1120).
    Supersampled at 2x (7120x4480) for razor-sharp 300-DPI curves.
    """
    W, H, SS = 3560, 2240, 2
    sw, sh = W * SS, H * SS
    cx, cy = (W // 2) * SS, (H // 2) * SS

    # Palette tokens
    if is_dark_tee:
        stroke_col = (24, 36, 56, 255)     # crisp dark navy keylines separating layers
        bezel_col = (245, 243, 236, 255)   # warm bone-white bezel & ribbons
        outer_halo = (245, 243, 236, 255)  # clean outer silhouette on dark fabric
        gold_col = (247, 196, 79, 255)     # #F7C44F
        coral_col = (238, 117, 77, 255)    # #EE754D
        rivet_fill = (24, 36, 56, 255)
        rivet_core = (245, 243, 236, 255)
    else:
        stroke_col = (24, 36, 56, 255)     # bold deep navy outlines pop on white shirts
        bezel_col = (250, 246, 238, 255)   # subtle warm cream interior ring
        outer_halo = (24, 36, 56, 255)     # crisp deep navy outer contour
        gold_col = (244, 185, 66, 255)     # #F4B942
        coral_col = (232, 106, 66, 255)    # #E86A42
        rivet_fill = (24, 36, 56, 255)
        rivet_core = (250, 246, 238, 255)

    img = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # 1. Flanking ribbon banner tabs (drawn BEHIND the porthole ring)
    # Left tab extends x=40..840, Right tab extends x=2720..3520, vertical height 276 px
    ry0 = cy - 138 * SS
    ry1 = cy + 138 * SS
    bd = 18 * SS  # bold keyline stroke width
    for side in (-1, 1):
        if side == -1:
            x_outer = 40 * SS
            x_inner = 860 * SS
            notch_x = x_outer + 76 * SS
            poly = [(x_outer, ry0), (x_inner, ry0), (x_inner, ry1), (x_outer, ry1), (notch_x, cy)]
            d.polygon(poly, fill=outer_halo)
            poly_in = [
                (x_outer + bd * 1.4, ry0 + bd),
                (x_inner, ry0 + bd),
                (x_inner, ry1 - bd),
                (x_outer + bd * 1.4, ry1 - bd),
                (notch_x + bd, cy),
            ]
            d.polygon(poly_in, fill=bezel_col)
            # Crisp gold & coral horizontal trim bars inside tab
            bar_h = 22 * SS
            d.rectangle([x_outer + 88 * SS, ry0 + bd + 14 * SS, x_inner - 10 * SS, ry0 + bd + 14 * SS + bar_h], fill=coral_col)
            d.rectangle([x_outer + 88 * SS, ry1 - bd - 14 * SS - bar_h, x_inner - 10 * SS, ry1 - bd - 14 * SS], fill=gold_col)
        else:
            x_inner = 2700 * SS
            x_outer = 3520 * SS
            notch_x = x_outer - 76 * SS
            poly = [(x_inner, ry0), (x_outer, ry0), (notch_x, cy), (x_outer, ry1), (x_inner, ry1)]
            d.polygon(poly, fill=outer_halo)
            poly_in = [
                (x_inner, ry0 + bd),
                (x_outer - bd * 1.4, ry0 + bd),
                (notch_x - bd, cy),
                (x_outer - bd * 1.4, ry1 - bd),
                (x_inner, ry1 - bd),
            ]
            d.polygon(poly_in, fill=bezel_col)
            bar_h = 22 * SS
            d.rectangle([x_inner + 10 * SS, ry0 + bd + 14 * SS, x_outer - 88 * SS, ry0 + bd + 14 * SS + bar_h], fill=coral_col)
            d.rectangle([x_inner + 10 * SS, ry1 - bd - 14 * SS - bar_h, x_outer - 88 * SS, ry1 - bd - 14 * SS], fill=gold_col)

    # 2. Concentric bolted circular porthole bezel (hollow center!)
    r_outer_halo = 1094 * SS
    r_ring_out = 1068 * SS
    r_groove_out = 1044 * SS
    r_groove_in = 924 * SS
    r_ring_in = 900 * SS
    r_cut = 875 * SS  # leaves transparent hole overlapping 1800px scene (R=895px) by +20px!

    # Outer border ring
    d.ellipse([cx - r_outer_halo, cy - r_outer_halo, cx + r_outer_halo, cy + r_outer_halo], fill=outer_halo)
    # Main bezel fill
    d.ellipse([cx - r_ring_out, cy - r_ring_out, cx + r_ring_out, cy + r_ring_out], fill=bezel_col)
    # Thin dark outer groove line
    d.ellipse([cx - r_groove_out, cy - r_groove_out, cx + r_groove_out, cy + r_groove_out], outline=stroke_col, width=10 * SS)
    # Thin dark inner groove line
    d.ellipse([cx - r_groove_in, cy - r_groove_in, cx + r_groove_in, cy + r_groove_in], outline=stroke_col, width=10 * SS)
    # Bold inner edge frame around photo window
    d.ellipse([cx - r_ring_in, cy - r_ring_in, cx + r_ring_in, cy + r_ring_in], fill=stroke_col)

    # Punch transparent center window cleanly (RGBA zero alpha)
    hole_mask = Image.new("L", (sw, sh), 255)
    hd = ImageDraw.Draw(hole_mask)
    hd.ellipse([cx - r_cut, cy - r_cut, cx + r_cut, cy + r_cut], fill=0)
    # Combine alpha so inner hole is strictly 0
    a_arr = np.array(img.split()[3])
    hm_arr = np.array(hole_mask)
    img.putalpha(Image.fromarray(np.minimum(a_arr, hm_arr), mode="L"))

    # 3. 12 evenly spaced crisp nautical rivets around ring midline (every 30°, offset 15°)
    r_mid = 984 * SS
    riv_out = 34 * SS
    riv_in = 17 * SS
    d2 = ImageDraw.Draw(img)
    for k in range(12):
        ang = math.radians(k * 30.0 + 15.0)
        rx = cx + math.cos(ang) * r_mid
        ry = cy + math.sin(ang) * r_mid
        d2.ellipse([rx - riv_out, ry - riv_out, rx + riv_out, ry + riv_out], fill=rivet_fill)
        d2.ellipse([rx - riv_in, ry - riv_in, rx + riv_in, ry + riv_in], fill=rivet_core)

    return img.resize((W, H), Image.Resampling.LANCZOS)


def draw_ship_helm_frame(is_dark_tee: bool) -> Image.Image:
    """1200 x 1200 px RGBA 8-spoke ship's steering wheel centered at (600, 600).
    Supersampled at 4x (4800x4800) for razor-sharp pocket chest printing.
    """
    W, H, SS = 1200, 1200, 4
    sw, sh = W * SS, H * SS
    cx, cy = (W // 2) * SS, (H // 2) * SS

    if is_dark_tee:
        outer_col = (24, 36, 56, 255)
        main_col = (245, 243, 236, 255)    # crisp bone-white wheel
        rivet_col = (24, 36, 56, 255)
        inner_rim = (24, 36, 56, 255)
    else:
        outer_col = (24, 36, 56, 255)      # bold deep navy handles & rim
        main_col = (250, 246, 238, 255)    # warm cream wheel ring
        rivet_col = (24, 36, 56, 255)
        inner_rim = (24, 36, 56, 255)

    img = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # 1. Draw 8 turned nautical spoke handles (behind ring)
    def draw_rotated_spoke(angle_deg, color_fill, expand_px):
        rad = math.radians(angle_deg)
        ux, uy = math.cos(rad), math.sin(rad)
        px, py = -uy, ux
        # Turned handle profile: (dist from center, half-width)
        profile = [
            (405, 22 + expand_px),
            (448, 26 + expand_px),
            (462, 18 + expand_px),
            (516, 30 + expand_px),
            (548, 22 + expand_px),
        ]
        left_pts = [(cx + ux * r * SS + px * w * SS, cy + uy * r * SS + py * w * SS) for (r, w) in profile]
        right_pts = [(cx + ux * r * SS - px * w * SS, cy + uy * r * SS - py * w * SS) for (r, w) in reversed(profile)]
        d.polygon(left_pts + right_pts, fill=color_fill)
        # Rounded finial tip knob
        kx = cx + ux * 556 * SS
        ky = cy + uy * 556 * SS
        kr = (18 + expand_px) * SS
        d.ellipse([kx - kr, ky - kr, kx + kr, ky + kr], fill=color_fill)

    # Pass 1: outer outline silhouette
    for k in range(8):
        draw_rotated_spoke(k * 45.0, outer_col, expand_px=12)
    # Pass 2: inner fill (bone-white on Dark, navy-trimmed cream on Light)
    spoke_inner = main_col if is_dark_tee else (245, 243, 236, 255)
    for k in range(8):
        draw_rotated_spoke(k * 45.0, spoke_inner, expand_px=0)

    # 2. Outer wheel ring
    r_out_bd = 442 * SS
    r_out = 424 * SS
    r_in_bd = 354 * SS
    r_cut = 338 * SS  # overlaps 710px wave scene (R=350px) by +12px!

    d.ellipse([cx - r_out_bd, cy - r_out_bd, cx + r_out_bd, cy + r_out_bd], fill=outer_col)
    d.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out], fill=main_col)
    d.ellipse([cx - r_in_bd, cy - r_in_bd, cx + r_in_bd, cy + r_in_bd], fill=inner_rim)

    # Punch transparent center window cleanly
    hole_mask = Image.new("L", (sw, sh), 255)
    hd = ImageDraw.Draw(hole_mask)
    hd.ellipse([cx - r_cut, cy - r_cut, cx + r_cut, cy + r_cut], fill=0)
    a_arr = np.array(img.split()[3])
    hm_arr = np.array(hole_mask)
    img.putalpha(Image.fromarray(np.minimum(a_arr, hm_arr), mode="L"))

    # 3. 8 subtle rivet dots between spokes
    d2 = ImageDraw.Draw(img)
    r_mid = 389 * SS
    riv = 11 * SS
    for k in range(8):
        ang = math.radians(k * 45.0 + 22.5)
        rx = cx + math.cos(ang) * r_mid
        ry = cy + math.sin(ang) * r_mid
        d2.ellipse([rx - riv, ry - riv, rx + riv, ry + riv], fill=rivet_col)

    return img.resize((W, H), Image.Resampling.LANCZOS)


def main() -> None:
    back_scene = extract_circular_scene(RAW_DIR / "01_back_porthole_scene_raw.png", out_size=1800, mask_inset_px=5, inset_frac=0.015)
    back_scene.save(ASSETS_DIR / "back_porthole_scene.png")

    front_scene = extract_circular_scene(RAW_DIR / "02_front_wave_scene_raw.png", out_size=710, mask_inset_px=5, inset_frac=0.018)
    front_scene.save(ASSETS_DIR / "front_wave_scene.png")

    bf_dark = draw_porthole_and_ribbons(is_dark_tee=True)
    bf_dark.save(ASSETS_DIR / "back_porthole_frame_dark.png")
    bf_light = draw_porthole_and_ribbons(is_dark_tee=False)
    bf_light.save(ASSETS_DIR / "back_porthole_frame_light.png")

    ff_dark = draw_ship_helm_frame(is_dark_tee=True)
    ff_dark.save(ASSETS_DIR / "front_helm_frame_dark.png")
    ff_light = draw_ship_helm_frame(is_dark_tee=False)
    ff_light.save(ASSETS_DIR / "front_helm_frame_light.png")

    # Quick visual asset check sheet (Light on white, Dark on deep navy)
    sheet = Image.new("RGB", (2000, 1200), (247, 247, 245))
    dr = ImageDraw.Draw(sheet)
    dr.rectangle([1000, 0, 2000, 1200], fill=(23, 29, 40))

    for col, (bf, ff, bg_rgb) in enumerate([
        (bf_light, ff_light, (247, 247, 245)),
        (bf_dark, ff_dark, (23, 29, 40)),
    ]):
        # Back composite tile
        bt = Image.new("RGBA", bf.size, (*bg_rgb, 255))
        bt.alpha_composite(back_scene, dest=((bf.width - back_scene.width) // 2, (bf.height - back_scene.height) // 2))
        bt.alpha_composite(bf)
        bt_s = bt.convert("RGB").resize((920, int(920 * bt.height / bt.width)), Image.Resampling.LANCZOS)
        sheet.paste(bt_s, (col * 1000 + 40, 40))

        # Front composite tile
        ft = Image.new("RGBA", ff.size, (*bg_rgb, 255))
        ft.alpha_composite(front_scene, dest=((ff.width - front_scene.width) // 2, (ff.height - front_scene.height) // 2))
        ft.alpha_composite(ff)
        ft_s = ft.convert("RGB").resize((460, 460), Image.Resampling.LANCZOS)
        sheet.paste(ft_s, (col * 1000 + 270, 680))

    sheet.save(ROOT / "03_psd_assets" / "_scratch_assets_check.jpg", quality=90)

    print("Generated 6 assets in:", ASSETS_DIR)
    for f in sorted(ASSETS_DIR.glob("*.png")):
        im = Image.open(f)
        print(f"  {f.name:30s} {im.size} {im.mode} {f.stat().st_size:>9,} bytes")


if __name__ == "__main__":
    main()
