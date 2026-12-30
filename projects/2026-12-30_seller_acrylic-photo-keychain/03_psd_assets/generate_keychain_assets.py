"""Generate 4x supersampled 300-DPI parametric RGBA assets for the
1 layer - 1 side - Custom shaped Keychain (M) - FS (1).psd factory template (1200x2400).
Uses PIL.Image exclusively (Unicode-safe on Windows). Zero AI calls.
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(r"D:\Tài Liệu\pod-ideas\projects\2026-12-30_seller_acrylic-photo-keychain")
ASSETS_DIR = ROOT / "03_psd_assets" / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)
(ROOT / "03_psd_assets" / "previews").mkdir(parents=True, exist_ok=True)
(ROOT / "04_psd_output").mkdir(parents=True, exist_ok=True)

W, H = 1200, 2400
SS = 4  # 4x supersampling for razor-sharp smooth curves

# Factory geometry inside yellow safe zones (x=47..1152, top y=47..1152, bot y=1247..2353)
CX = 600
BODY_X0, BODY_X1 = 272, 928       # width = 656 px
BODY_Y0, BODY_Y1 = 158, 1140      # height = 982 px (exact ~2:3 Polaroid aspect)
BODY_R = 42                       # outer corner radius
TAB_CY = 121                      # eyelet center Y (top half)
TAB_R_OUTER = 61                  # top edge at y=60 (safely inside y>=50)
TAB_R_INNER = 19                  # hang hole diameter 38px = 0.127 in >= 0.09 in; wall = 42px = 0.140 in (0.13-0.15 in!)
FILLET_W = 24                     # subtle fillet skirt where tab meets top edge

# Photo window (shifted +1200 into bottom FILE DESIGN half)
DESIGN_DY = 1200
PHOTO_X0, PHOTO_X1 = 316, 884     # width = 568 px (44px side margin)
PHOTO_Y0, PHOTO_Y1 = 1402, 2058   # height = 656 px (44px top margin below body top 1358)
PHOTO_R = 34


def make_keychain_mask(dy: int, with_hole: bool = True) -> Image.Image:
    """Builds exact 4x supersampled binary/AA alpha mask (L mode, 1200x2400)."""
    sw, sh = W * SS, H * SS
    mask = Image.new("L", (sw, sh), 0)
    draw = ImageDraw.Draw(mask)

    cx = CX * SS
    bx0, bx1 = BODY_X0 * SS, BODY_X1 * SS
    by0, by1 = (BODY_Y0 + dy) * SS, (BODY_Y1 + dy) * SS
    br = BODY_R * SS

    tcy = (TAB_CY + dy) * SS
    tr_out = TAB_R_OUTER * SS
    tr_in = TAB_R_INNER * SS

    # 1. Main rounded rectangle body
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=br, fill=255)

    # 2. Smooth tab skirt / bridge joining outer eyelet circle to body top edge
    bridge_x0 = cx - tr_out
    bridge_x1 = cx + tr_out
    draw.rectangle([bridge_x0, tcy, bridge_x1, by0 + br], fill=255)

    # Subtle concave fillets on left & right shoulders where tab meets body top edge
    # Draw small outer fill blocks then punch tangent circles so transition is crisp & organic
    fr = 20 * SS
    for side in (-1, 1):
        # Corner block bridging vertical tab wall and horizontal body top edge
        if side == -1:
            x_wall = bridge_x0
            draw.rectangle([x_wall - fr, by0 - fr, x_wall, by0], fill=255)
            draw.ellipse([x_wall - 2 * fr, by0 - 2 * fr, x_wall, by0], fill=0)
        else:
            x_wall = bridge_x1
            draw.rectangle([x_wall, by0 - fr, x_wall + fr, by0], fill=255)
            draw.ellipse([x_wall, by0 - 2 * fr, x_wall + 2 * fr, by0], fill=0)

    # 3. Outer circular eyelet cap
    draw.ellipse([cx - tr_out, tcy - tr_out, cx + tr_out, tcy + tr_out], fill=255)

    # 4. Punch inner hang hole cleanly
    if with_hole:
        draw.ellipse([cx - tr_in, tcy - tr_in, cx + tr_in, tcy + tr_in], fill=0)

    return mask.resize((W, H), Image.Resampling.LANCZOS)


def solid_rgba_from_mask(mask: Image.Image, rgb: tuple[int, int, int]) -> Image.Image:
    out = Image.new("RGBA", mask.size, (rgb[0], rgb[1], rgb[2], 0))
    out.putalpha(mask)
    return out


def make_clear_preview_rgba(mask: Image.Image) -> Image.Image:
    """Subtle frosted clear acrylic guide with fine 2px inner rim (placed hidden by default)."""
    sw, sh = W * SS, H * SS
    inner = mask.resize((sw, sh), Image.Resampling.BILINEAR)
    # Build crisp outline by eroding mask using MinFilter
    from PIL import ImageFilter
    eroded = mask.filter(ImageFilter.MinFilter(5))
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px_m = mask.load()
    px_e = eroded.load()
    px_o = out.load()
    for y in range(1200, H):
        for x in range(250, 950):
            am = px_m[x, y]
            if am == 0:
                continue
            ae = px_e[x, y]
            edge = max(0, am - ae)
            # Subtle translucent fill + crisp subtle rim line
            fill_a = int(am * 0.22)
            rim_a = int(edge * 0.65)
            final_a = min(255, max(fill_a, rim_a))
            if rim_a > fill_a:
                px_o[x, y] = (170, 176, 186, final_a)
            else:
                px_o[x, y] = (224, 228, 235, final_a)
    return out


def make_photo_mask() -> Image.Image:
    sw, sh = W * SS, H * SS
    m = Image.new("L", (sw, sh), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle(
        [PHOTO_X0 * SS, PHOTO_Y0 * SS, PHOTO_X1 * SS, PHOTO_Y1 * SS],
        radius=PHOTO_R * SS,
        fill=255,
    )
    mask = m.resize((W, H), Image.Resampling.LANCZOS)
    return solid_rgba_from_mask(mask, (128, 128, 128))


def make_divider_dash(rgb: tuple[int, int, int]) -> Image.Image:
    sw, sh = W * SS, H * SS
    m = Image.new("L", (sw, sh), 0)
    d = ImageDraw.Draw(m)
    dw, dh = 48, 5
    cy = 2195
    d.rounded_rectangle(
        [(CX - dw // 2) * SS, (cy - dh // 2) * SS, (CX + dw // 2) * SS, (cy + dh // 2 + 1) * SS],
        radius=3 * SS,
        fill=255,
    )
    return solid_rgba_from_mask(m.resize((W, H), Image.Resampling.LANCZOS), rgb)


def make_sample_photo() -> Image.Image:
    """Cleanly crops the sunlit color couple portrait from Concept 01 (center keychain)
    and places it covering the photo window with +16px bleed on all sides."""
    concept_path = ROOT / "02_concepts" / "concept_01_polish_trio.png"
    img = Image.open(concept_path).convert("RGB")
    iw, ih = img.size  # 1024x1024
    # Center keychain color photo window inside 1024x1024 concept_01
    # Measured visually: ~x=[408..616], y=[410..672] (avoid rounded corners with slight inset)
    crop = img.crop((int(iw * 0.405), int(ih * 0.405), int(iw * 0.600), int(ih * 0.648)))
    bleed = 16
    target_w = (PHOTO_X1 - PHOTO_X0) + 2 * bleed
    target_h = (PHOTO_Y1 - PHOTO_Y0) + 2 * bleed
    cw, ch = crop.size
    scale = max(target_w / cw, target_h / ch)
    resized = crop.resize((int(round(cw * scale)), int(round(ch * scale))), Image.Resampling.LANCZOS)
    rw, rh = resized.size
    ox = (rw - target_w) // 2
    oy = (rh - target_h) // 2
    fitted = resized.crop((ox, oy, ox + target_w, oy + target_h)).convert("RGBA")

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.paste(fitted, (PHOTO_X0 - bleed, PHOTO_Y0 - bleed))
    return canvas


def main() -> None:
    cut_mask = make_keychain_mask(dy=0, with_hole=True)
    design_mask = make_keychain_mask(dy=DESIGN_DY, with_hole=True)

    solid_rgba_from_mask(cut_mask, (0, 0, 0)).save(ASSETS_DIR / "file_cut_solid_black.png")
    solid_rgba_from_mask(design_mask, (20, 20, 24)).save(ASSETS_DIR / "body_black.png")
    solid_rgba_from_mask(design_mask, (248, 248, 246)).save(ASSETS_DIR / "body_white.png")
    make_clear_preview_rgba(design_mask).save(ASSETS_DIR / "body_clear_preview.png")
    # Binary diecut mask for strict 0px outside check
    design_mask.point(lambda v: 255 if v > 0 else 0).save(ASSETS_DIR / "diecut_design_mask.png")
    make_photo_mask().save(ASSETS_DIR / "photo_1_mask.png")
    make_sample_photo().save(ASSETS_DIR / "sample_couple_photo.png")
    make_divider_dash((246, 245, 240)).save(ASSETS_DIR / "divider_dash_white.png")
    make_divider_dash((25, 25, 29)).save(ASSETS_DIR / "divider_dash_dark.png")

    print("Generated all 9 assets in:", ASSETS_DIR)
    for f in sorted(ASSETS_DIR.glob("*.png")):
        im = Image.open(f)
        print(f"  {f.name:28s} {im.size} {im.mode} {f.stat().st_size:>8,} bytes")


if __name__ == "__main__":
    main()
