"""Render an Amazon-ready numbered COLOR DESIGN OPTION sheet from a single JSON config.

Guarantees identical placeholder text across every colorway tile (preventing manual
copy-paste mistakes), crisp 2x-supersampled circle badges, high-contrast mobile-legible
labels, and colorway-matched soft glow typography.
"""

import argparse
import json
import os
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


DEFAULT_SCRIPT_FONTS = [
    r"C:\Windows\Fonts\VLADIMIR.TTF",
    r"C:\Windows\Fonts\SCRIPTBL.TTF",
    r"C:\Windows\Fonts\BRUSHSCI.TTF",
    r"C:\Windows\Fonts\VIVALDII.TTF",
    r"C:\Windows\Fonts\FRSCRIPT.TTF",
    r"C:\Windows\Fonts\georgiai.ttf",
]
DEFAULT_SERIF_FONTS = [
    r"C:\Windows\Fonts\georgiab.ttf",
    r"C:\Windows\Fonts\timesbd.ttf",
    r"C:\Windows\Fonts\BOOKOSB.TTF",
    r"C:\Windows\Fonts\georgia.ttf",
]
DEFAULT_SANS_FONTS = [
    r"C:\Windows\Fonts\arialbd.ttf",
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\bahnschrift.ttf",
]


def parse_hex_color(value: str) -> Tuple[int, int, int]:
    """Parse '#RRGGBB' hex string into (R, G, B) tuple."""
    cleaned = value.strip().lstrip("#")
    if len(cleaned) != 6:
        raise ValueError(f"Invalid hex color '{value}', expected '#RRGGBB'")
    return int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16)


def blend_with_white(rgb: Tuple[int, int, int], white_mix: float) -> Tuple[int, int, int]:
    """Blend an RGB accent color toward pure white for bright readable text cores."""
    t = float(np.clip(white_mix, 0.0, 1.0))
    return (
        int(round(rgb[0] * (1.0 - t) + 255 * t)),
        int(round(rgb[1] * (1.0 - t) + 255 * t)),
        int(round(rgb[2] * (1.0 - t) + 255 * t)),
    )


def resolve_font(explicit: Optional[str], fallbacks: List[str]) -> str:
    """Resolve an existing TrueType font file path."""
    if explicit:
        if os.path.isfile(explicit):
            return explicit
        raise FileNotFoundError(f"Configured font not found: {explicit}")
    for path in fallbacks:
        if os.path.isfile(path):
            return path
    raise FileNotFoundError(f"No usable font found among: {fallbacks}")


def draw_circle_badge(
    number_text: str, radius: int, stroke_width: int, color: Tuple[int, int, int], font_path: str, font_size: int
) -> Image.Image:
    """Render a crisp 2x supersampled circular number badge as RGBA."""
    ss = 2
    pad = 8 * ss
    r_ss = radius * ss
    dim = r_ss * 2 + pad * 2
    badge = Image.new("RGBA", (dim, dim), (0, 0, 0, 0))
    draw = ImageDraw.Draw(badge)

    bbox = [pad, pad, pad + r_ss * 2, pad + r_ss * 2]
    draw.ellipse(bbox, outline=(*color, 255), width=stroke_width * ss)

    font = ImageFont.truetype(font_path, font_size * ss)
    tb = draw.textbbox((0, 0), number_text, font=font)
    tw = tb[2] - tb[0]
    th = tb[3] - tb[1]
    tx = dim / 2.0 - tw / 2.0 - tb[0]
    ty = dim / 2.0 - th / 2.0 - tb[1]
    draw.text((tx, ty), number_text, font=font, fill=(*color, 255))

    final_dim = dim // ss
    return badge.resize((final_dim, final_dim), Image.LANCZOS)


def measure_tracked_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, tracking: int) -> int:
    """Return total pixel width of a string rendered with extra character tracking."""
    if not text:
        return 0
    total = 0
    for idx, ch in enumerate(text):
        adv = draw.textlength(ch, font=font)
        total += int(round(adv))
        if idx < len(text) - 1:
            total += tracking
    return total


def draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    center_xy: Tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int, int],
    tracking: int = 0,
) -> None:
    """Draw horizontally centered text with custom letter tracking."""
    if tracking <= 0:
        tb = draw.textbbox((0, 0), text, font=font)
        tw = tb[2] - tb[0]
        th = tb[3] - tb[1]
        tx = center_xy[0] - tw / 2.0 - tb[0]
        ty = center_xy[1] - th / 2.0 - tb[1]
        draw.text((tx, ty), text, font=font, fill=fill)
        return

    total_w = measure_tracked_text(draw, text, font, tracking)
    tb = draw.textbbox((0, 0), text, font=font)
    th = tb[3] - tb[1]
    cur_x = center_xy[0] - total_w / 2.0
    ty = center_xy[1] - th / 2.0 - tb[1]
    for ch in text:
        draw.text((cur_x, ty), ch, font=font, fill=fill)
        cur_x += int(round(draw.textlength(ch, font=font))) + tracking


def warp_arch_rgba(im: Image.Image, arch_px: float) -> Image.Image:
    """Gently curve an RGBA text layer upward in the center using cubic remap."""
    if abs(arch_px) < 0.5:
        return im
    arr = np.array(im, dtype=np.uint8)
    h, w, _ = arr.shape
    xs = np.arange(w, dtype=np.float32)
    cx = (w - 1) / 2.0
    half_w = max(cx, 1.0)
    norm_x = (xs - cx) / half_w
    # Negative shift moves center pixels UP; shift is 0 at edges and -arch_px at center.
    # Remap pulls source pixel from y - dy so output pixel at y displays upward-shifted text.
    dy = -arch_px * (1.0 - norm_x * norm_x)
    map_x = np.broadcast_to(xs[None, :], (h, w)).astype(np.float32)
    ys = np.arange(h, dtype=np.float32)[:, None]
    map_y = (ys - dy[None, :]).astype(np.float32)

    warped = cv2.remap(
        arr,
        map_x,
        map_y,
        interpolation=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(0, 0, 0, 0),
    )
    return Image.fromarray(warped, mode="RGBA")


def render_glow_text_layer(
    canvas_size: Tuple[int, int],
    center_xy: Tuple[float, float],
    text: str,
    font_path: str,
    font_size: int,
    core_color: Tuple[int, int, int],
    glow_color: Tuple[int, int, int],
    glow_radius: float = 8.0,
    glow_strength: float = 1.6,
    shadow_radius: float = 4.0,
    tracking: int = 0,
    arch_px: float = 0.0,
    max_width: Optional[int] = None,
) -> Image.Image:
    """Render a centered text layer with dark shadow, colored outer glow, and crisp core."""
    w, h = canvas_size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dummy_draw = ImageDraw.Draw(layer)

    actual_size = font_size
    font = ImageFont.truetype(font_path, actual_size)
    if max_width:
        while actual_size > 14:
            tw = (
                measure_tracked_text(dummy_draw, text, font, tracking)
                if tracking > 0
                else (dummy_draw.textbbox((0, 0), text, font=font)[2] - dummy_draw.textbbox((0, 0), text, font=font)[0])
            )
            if tw <= max_width:
                break
            actual_size -= 2
            font = ImageFont.truetype(font_path, actual_size)

    # Render straight text onto a padded local box so arch warp has headroom
    pad_y = int(abs(arch_px)) + int(glow_radius * 3) + 24
    box_w = w
    box_h = max(actual_size * 2 + pad_y * 2, 120)
    local_cy = box_h / 2.0

    core_box = Image.new("RGBA", (box_w, box_h), (0, 0, 0, 0))
    c_draw = ImageDraw.Draw(core_box)
    draw_tracked_text(c_draw, (center_xy[0], local_cy), text, font, (*core_color, 255), tracking=tracking)

    glow_box = Image.new("RGBA", (box_w, box_h), (0, 0, 0, 0))
    if glow_radius > 0 and glow_strength > 0:
        g_draw = ImageDraw.Draw(glow_box)
        draw_tracked_text(g_draw, (center_xy[0], local_cy), text, font, (*glow_color, 255), tracking=tracking)
        glow_box = glow_box.filter(ImageFilter.GaussianBlur(radius=glow_radius))
        if abs(glow_strength - 1.0) > 1e-3:
            g_arr = np.array(glow_box, dtype=np.float32)
            g_arr[:, :, 3] = np.clip(g_arr[:, :, 3] * glow_strength, 0, 255)
            glow_box = Image.fromarray(g_arr.astype(np.uint8), mode="RGBA")

    shadow_box = Image.new("RGBA", (box_w, box_h), (0, 0, 0, 0))
    if shadow_radius > 0:
        s_draw = ImageDraw.Draw(shadow_box)
        draw_tracked_text(s_draw, (center_xy[0], local_cy + 2), text, font, (0, 0, 0, 235), tracking=tracking)
        shadow_box = shadow_box.filter(ImageFilter.GaussianBlur(radius=shadow_radius))

    combined_box = Image.new("RGBA", (box_w, box_h), (0, 0, 0, 0))
    combined_box.alpha_composite(shadow_box, (0, 0))
    combined_box.alpha_composite(glow_box, (0, 0))
    combined_box.alpha_composite(core_box, (0, 0))

    if abs(arch_px) >= 0.5:
        combined_box = warp_arch_rgba(combined_box, arch_px)

    paste_y = int(round(center_xy[1] - local_cy))
    layer.alpha_composite(combined_box, (0, paste_y))
    return layer


def draw_flourish_divider(
    cell: Image.Image,
    cx: int,
    cy: int,
    half_width: int,
    tint_rgb: Tuple[int, int, int],
) -> None:
    """Draw a subtle glowing tapered horizontal divider with small center diamond."""
    w, h = cell.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    core = blend_with_white(tint_rgb, 0.45)

    steps = max(20, half_width)
    for dx in range(-half_width, half_width + 1):
        alpha = int(round(200 * (1.0 - abs(dx) / float(half_width)) ** 1.4))
        if abs(dx) < 10:
            alpha = 0
        if alpha > 0:
            draw.line([(cx + dx, cy), (cx + dx, cy)], fill=(*core, alpha), width=2)

    d = 5
    draw.polygon([(cx, cy - d), (cx + d, cy), (cx, cy + d), (cx - d, cy)], fill=(*core, 235))
    glow = overlay.filter(ImageFilter.GaussianBlur(radius=2.0))
    cell.alpha_composite(glow, (0, 0))
    cell.alpha_composite(overlay, (0, 0))


def render_cell(
    variant: Dict[str, object],
    cell_size: Tuple[int, int],
    slots: Dict[str, object],
    badge_style: Dict[str, object],
    fonts: Dict[str, str],
    config_dir: str,
) -> Image.Image:
    """Render one complete colorway tile including badge, artwork, and placeholder texts."""
    cw, ch = cell_size
    cell = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

    # 1. Badge at top center of cell
    badge_radius = int(badge_style.get("radius", 34))
    badge_stroke = int(badge_style.get("stroke_width", 5))
    badge_color = parse_hex_color(str(badge_style.get("color", "#FFFFFF")))
    badge_font_size = int(badge_style.get("font_size", 42))
    badge_top_y = int(round(ch * float(badge_style.get("y_ratio", 0.015))))

    badge = draw_circle_badge(
        number_text=str(variant["number"]),
        radius=badge_radius,
        stroke_width=badge_stroke,
        color=badge_color,
        font_path=fonts["sans"],
        font_size=badge_font_size,
    )
    cell.alpha_composite(badge, ((cw - badge.size[0]) // 2, badge_top_y))

    # 2. Artwork centered inside cell artwork frame
    art_raw = str(variant["image"])
    art_path = art_raw if os.path.isabs(art_raw) else os.path.join(config_dir, art_raw)
    art_im = Image.open(art_path).convert("RGBA")

    art_top_y = int(round(ch * float(slots.get("art_y_ratio", 0.105))))
    art_max_h = int(round(ch * float(slots.get("art_h_ratio", 0.875))))
    art_max_w = int(round(cw * float(slots.get("art_w_ratio", 0.94))))
    scale = min(art_max_w / float(art_im.size[0]), art_max_h / float(art_im.size[1]))
    aw = max(1, int(round(art_im.size[0] * scale)))
    ah = max(1, int(round(art_im.size[1] * scale)))
    art_scaled = art_im.resize((aw, ah), Image.LANCZOS)
    art_x = (cw - aw) // 2
    art_y = art_top_y + (art_max_h - ah) // 2
    cell.alpha_composite(art_scaled, (art_x, art_y))

    # 3. Colorway tint & shared placeholder text slots
    tint_rgb = parse_hex_color(str(variant.get("tint", "#FFFFFF")))
    script_core = blend_with_white(tint_rgb, float(slots.get("script_white_mix", 0.72)))
    serif_core = parse_hex_color(str(slots.get("serif_color", "#F4F6FA")))

    # Top curved script text ("Custom Text")
    top_text = str(slots.get("top_text", "Custom Text"))
    if top_text:
        top_layer = render_glow_text_layer(
            canvas_size=(cw, ch),
            center_xy=(cw * 0.5, ch * float(slots.get("top_y_ratio", 0.165))),
            text=top_text,
            font_path=fonts["script"],
            font_size=int(round(cw * float(slots.get("top_size_ratio", 0.095)))),
            core_color=script_core,
            glow_color=tint_rgb,
            glow_radius=8.0,
            glow_strength=1.55,
            shadow_radius=3.5,
            arch_px=float(slots.get("top_arch_px", 18.0)),
            max_width=int(cw * 0.82),
        )
        cell.alpha_composite(top_layer, (0, 0))

    # Left & right Sunrise/Sunset + Date pairs (high-contrast legible serif)
    side_y = ch * float(slots.get("side_y_ratio", 0.545))
    side_gap_y = ch * float(slots.get("side_sub_dy_ratio", 0.032))
    left_x = cw * float(slots.get("left_x_ratio", 0.155))
    right_x = cw * float(slots.get("right_x_ratio", 0.845))
    label_sz = int(round(cw * float(slots.get("side_label_size_ratio", 0.025))))
    sub_sz = int(round(cw * float(slots.get("side_sub_size_ratio", 0.023))))

    for x_pos, lbl_key, sub_key in (
        (left_x, "left_label", "left_sub"),
        (right_x, "right_label", "right_sub"),
    ):
        lbl = str(slots.get(lbl_key, ""))
        sub = str(slots.get(sub_key, ""))
        if lbl:
            cell.alpha_composite(
                render_glow_text_layer(
                    canvas_size=(cw, ch),
                    center_xy=(x_pos, side_y),
                    text=lbl,
                    font_path=fonts["serif"],
                    font_size=label_sz,
                    core_color=serif_core,
                    glow_color=tint_rgb,
                    glow_radius=4.0,
                    glow_strength=0.9,
                    shadow_radius=5.0,
                    tracking=1,
                ),
                (0, 0),
            )
        if sub:
            cell.alpha_composite(
                render_glow_text_layer(
                    canvas_size=(cw, ch),
                    center_xy=(x_pos, side_y + side_gap_y),
                    text=sub,
                    font_path=fonts["serif"],
                    font_size=sub_sz,
                    core_color=serif_core,
                    glow_color=tint_rgb,
                    glow_radius=3.5,
                    glow_strength=0.85,
                    shadow_radius=5.0,
                    tracking=1,
                ),
                (0, 0),
            )

    # Bottom Name ("Name Here")
    name_text = str(slots.get("name_text", "Name Here"))
    if name_text:
        cell.alpha_composite(
            render_glow_text_layer(
                canvas_size=(cw, ch),
                center_xy=(cw * 0.5, ch * float(slots.get("name_y_ratio", 0.845))),
                text=name_text,
                font_path=fonts["script"],
                font_size=int(round(cw * float(slots.get("name_size_ratio", 0.090)))),
                core_color=script_core,
                glow_color=tint_rgb,
                glow_radius=7.5,
                glow_strength=1.45,
                shadow_radius=4.0,
                max_width=int(cw * 0.82),
            ),
            (0, 0),
        )

    # Subtle flourish divider
    if slots.get("show_divider", True):
        draw_flourish_divider(
            cell,
            cx=cw // 2,
            cy=int(round(ch * float(slots.get("divider_y_ratio", 0.896)))),
            half_width=int(round(cw * 0.24)),
            tint_rgb=tint_rgb,
        )

    # Bottom quote ("CUSTOM QUOTES")
    quote_text = str(slots.get("quote_text", "CUSTOM QUOTES"))
    if quote_text:
        cell.alpha_composite(
            render_glow_text_layer(
                canvas_size=(cw, ch),
                center_xy=(cw * 0.5, ch * float(slots.get("quote_y_ratio", 0.928))),
                text=quote_text,
                font_path=fonts["serif"],
                font_size=int(round(cw * float(slots.get("quote_size_ratio", 0.028)))),
                core_color=blend_with_white(tint_rgb, 0.80),
                glow_color=tint_rgb,
                glow_radius=4.0,
                glow_strength=0.95,
                shadow_radius=4.0,
                tracking=3,
                max_width=int(cw * 0.82),
            ),
            (0, 0),
        )

    return cell


def _fit_rgba_in_box(im: Image.Image, box_w: int, box_h: int) -> Image.Image:
    """Scale an image to fit inside (box_w, box_h) preserving aspect ratio."""
    iw, ih = im.size
    if iw <= 0 or ih <= 0:
        return im.convert("RGBA")
    sc = min(box_w / float(iw), box_h / float(ih))
    nw = max(1, int(round(iw * sc)))
    nh = max(1, int(round(ih * sc)))
    return im.convert("RGBA").resize((nw, nh), Image.LANCZOS)


def render_generic_cell(
    variant: Dict[str, object],
    cell_size: Tuple[int, int],
    badge_style: Dict[str, object],
    fonts: Dict[str, str],
    config_dir: str,
    label_color: Tuple[int, int, int],
    tile_bg_rgb: Optional[Tuple[int, int, int]] = None,
    pair_orientation: str = "horizontal",
) -> Image.Image:
    """Render one aspect-preserving numbered tile for multi-carrier option sheets (1:1, 1.6:1, front+back)."""
    cw, ch = cell_size
    cell = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw = ImageDraw.Draw(cell)

    if tile_bg_rgb is not None:
        draw.rounded_rectangle([2, 2, cw - 3, ch - 3], radius=16, fill=(*tile_bg_rgb, 255))

    pad_top = int(round(ch * 0.04))
    label_str = str(variant.get("label", "")).strip()
    caption_h = int(round(ch * 0.13)) if label_str else int(round(ch * 0.04))
    pad_x = int(round(cw * 0.05))
    img_area_w = max(40, cw - 2 * pad_x)
    img_area_h = max(40, ch - pad_top - caption_h)

    def _resolve_img(p_raw: object) -> Image.Image:
        p = str(p_raw)
        full = p if os.path.isabs(p) else os.path.join(config_dir, p)
        return Image.open(full).convert("RGBA")

    front_p = variant.get("front_image")
    back_p = variant.get("back_image")
    if front_p and back_p:
        gap = max(8, int(round(min(img_area_w, img_area_h) * 0.035)))
        f_im = _resolve_img(front_p)
        b_im = _resolve_img(back_p)
        if str(pair_orientation).lower() == "vertical":
            slot_h = max(20, (img_area_h - gap) // 2)
            f_fit = _fit_rgba_in_box(f_im, img_area_w, slot_h)
            b_fit = _fit_rgba_in_box(b_im, img_area_w, slot_h)
            cell.alpha_composite(f_fit, (pad_x + (img_area_w - f_fit.size[0]) // 2, pad_top + (slot_h - f_fit.size[1]) // 2))
            cell.alpha_composite(b_fit, (pad_x + (img_area_w - b_fit.size[0]) // 2, pad_top + slot_h + gap + (slot_h - b_fit.size[1]) // 2))
        else:
            slot_w = max(20, (img_area_w - gap) // 2)
            f_fit = _fit_rgba_in_box(f_im, slot_w, img_area_h)
            b_fit = _fit_rgba_in_box(b_im, slot_w, img_area_h)
            cell.alpha_composite(f_fit, (pad_x + (slot_w - f_fit.size[0]) // 2, pad_top + (img_area_h - f_fit.size[1]) // 2))
            cell.alpha_composite(b_fit, (pad_x + slot_w + gap + (slot_w - b_fit.size[0]) // 2, pad_top + (img_area_h - b_fit.size[1]) // 2))
    else:
        single_p = variant.get("image") or front_p or back_p
        if not single_p:
            raise ValueError(f"Variant {variant.get('number')} missing 'image' or 'front_image'/'back_image'.")
        art = _fit_rgba_in_box(_resolve_img(single_p), img_area_w, img_area_h)
        ax = pad_x + (img_area_w - art.size[0]) // 2
        ay = pad_top + (img_area_h - art.size[1]) // 2
        cell.alpha_composite(art, (ax, ay))

    # Crisp 2x supersampled circle badge with solid high-contrast backing disk
    badge_radius = int(badge_style.get("radius", max(20, int(round(min(cw, ch) * 0.056)))))
    badge_stroke = int(badge_style.get("stroke_width", 4))
    badge_font_sz = int(badge_style.get("font_size", int(round(badge_radius * 1.10))))
    badge_color = parse_hex_color(str(badge_style.get("color", "#FFFFFF")))
    badge = draw_circle_badge(str(variant["number"]), badge_radius, badge_stroke, badge_color, fonts["sans"], badge_font_sz)
    bw_px, bh_px = badge.size
    backing = Image.new("RGBA", (bw_px, bh_px), (0, 0, 0, 0))
    bdr = ImageDraw.Draw(backing)
    pad_b = 8
    bdr.ellipse([pad_b, pad_b, bw_px - pad_b, bh_px - pad_b], fill=(18, 20, 26, 232))
    backing.alpha_composite(badge)
    cell.alpha_composite(backing, (int(round(cw * 0.025)), int(round(ch * 0.025))))

    if label_str:
        lbl_size = max(18, int(round(cw * 0.052)))
        lbl_font = ImageFont.truetype(fonts["sans"], lbl_size)
        tb = draw.textbbox((0, 0), label_str, font=lbl_font)
        tw = tb[2] - tb[0]
        th = tb[3] - tb[1]
        tx = cw / 2.0 - tw / 2.0 - tb[0]
        ty = ch - caption_h / 2.0 - th / 2.0 - tb[1]
        draw.text((tx, ty), label_str, font=lbl_font, fill=(*label_color, 255))

    return cell


def build_multi_axis_sheet(cfg: Dict[str, object], fonts: Dict[str, str], config_dir: str, output_path: str) -> Tuple[int, int]:
    """Render stacked multi-axis option sections (e.g., Finish x Font x Photo Mode) into one image."""
    sections = list(cfg.get("sections", []))
    if not sections:
        raise ValueError("multi_axis layout requires a non-empty 'sections' list.")

    canvas_w = int(cfg.get("canvas_width", 2400))
    header_h = int(cfg.get("header_height", 190))
    margin_x = int(cfg.get("margin_x", 60))
    margin_bottom = int(cfg.get("margin_bottom", 60))
    col_gap = int(cfg.get("col_gap", 24))
    row_gap = int(cfg.get("row_gap", 24))
    section_gap = int(cfg.get("section_gap", 44))
    heading_h = int(cfg.get("section_heading_height", 74))

    bg_rgb = parse_hex_color(str(cfg.get("bg_color", "#F6F7F9")))
    title_color = parse_hex_color(str(cfg.get("title_color", "#14161B")))
    heading_color = parse_hex_color(str(cfg.get("heading_color", "#1F2430")))
    label_color = parse_hex_color(str(cfg.get("label_color", "#1F2430")))
    tile_bg_rgb = parse_hex_color(str(cfg["tile_bg_color"])) if cfg.get("tile_bg_color") else (255, 255, 255)
    badge_style = dict(cfg.get("badge_style", {"color": "#FFFFFF"}))
    pair_orient = str(cfg.get("pair_orientation", "horizontal"))

    plan = []
    total_h = header_h
    for sec in sections:
        items = list(sec.get("items", []))
        if not items:
            continue
        scols = max(1, int(sec.get("cols", 3)))
        srows = (len(items) + scols - 1) // scols
        cell_w = (canvas_w - 2 * margin_x - (scols - 1) * col_gap) // scols
        aspect = float(sec.get("tile_aspect", 1.0))
        cell_h = int(round(cell_w / max(0.25, aspect)))
        sec_h = heading_h + srows * cell_h + max(0, srows - 1) * row_gap
        plan.append((sec, items, scols, cell_w, cell_h, total_h))
        total_h += sec_h + section_gap
    total_h = max(header_h + margin_bottom, total_h - section_gap + margin_bottom)

    sheet = Image.new("RGBA", (canvas_w, total_h), (*bg_rgb, 255))
    draw = ImageDraw.Draw(sheet)

    title = str(cfg.get("title", "CUSTOMIZATION OPTIONS"))
    if title:
        t_font = ImageFont.truetype(fonts["sans"], int(cfg.get("title_font_size", 86)))
        tb = draw.textbbox((0, 0), title, font=t_font)
        draw.text(
            (canvas_w / 2.0 - (tb[2] - tb[0]) / 2.0 - tb[0], header_h / 2.0 - (tb[3] - tb[1]) / 2.0 - tb[1]),
            title,
            font=t_font,
            fill=(*title_color, 255),
        )

    h_font = ImageFont.truetype(fonts["sans"], int(cfg.get("section_font_size", 42)))
    for sec, items, scols, cell_w, cell_h, sy in plan:
        heading = str(sec.get("heading", "")).strip()
        if heading:
            draw.text((margin_x, sy + 12), heading, font=h_font, fill=(*heading_color, 255))
            draw.line([(margin_x, sy + heading_h - 14), (canvas_w - margin_x, sy + heading_h - 14)], fill=(210, 214, 222, 255), width=2)
        sec_bg = parse_hex_color(str(sec["tile_bg_color"])) if sec.get("tile_bg_color") else tile_bg_rgb
        sec_lbl = parse_hex_color(str(sec["label_color"])) if sec.get("label_color") else label_color
        for idx, item in enumerate(items):
            r = idx // scols
            c = idx % scols
            cx = margin_x + c * (cell_w + col_gap)
            cy = sy + heading_h + r * (cell_h + row_gap)
            item_num = item.get("number", idx + 1)
            cell_im = render_generic_cell(
                variant={**item, "number": item_num},
                cell_size=(cell_w, cell_h),
                badge_style=badge_style,
                fonts=fonts,
                config_dir=config_dir,
                label_color=sec_lbl,
                tile_bg_rgb=sec_bg,
                pair_orientation=str(sec.get("pair_orientation", pair_orient)),
            )
            sheet.alpha_composite(cell_im, (cx, cy))

    out_dir = os.path.dirname(os.path.abspath(output_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    rgb_out = sheet.convert("RGB")
    if output_path.lower().endswith((".jpg", ".jpeg")):
        rgb_out.save(output_path, format="JPEG", quality=int(cfg.get("jpg_quality", 91)), subsampling=0, optimize=True)
    else:
        rgb_out.save(output_path, format="PNG", optimize=True)
    return canvas_w, total_h


def build_option_sheet(config_path: str, output_path: str) -> Tuple[int, int]:
    """Assemble the complete numbered COLOR DESIGN OPTION sheet (memorial_shirt, grid_generic, or multi_axis)."""
    with open(config_path, "r", encoding="utf-8-sig") as fh:
        cfg = json.load(fh)

    layout_mode = str(cfg.get("layout", "memorial_shirt")).strip().lower()
    config_dir = os.path.dirname(os.path.abspath(config_path))
    fonts_cfg = cfg.get("fonts", {})
    fonts = {
        "script": resolve_font(fonts_cfg.get("script"), DEFAULT_SCRIPT_FONTS),
        "serif": resolve_font(fonts_cfg.get("serif"), DEFAULT_SERIF_FONTS),
        "sans": resolve_font(fonts_cfg.get("sans"), DEFAULT_SANS_FONTS),
    }

    if layout_mode == "multi_axis":
        return build_multi_axis_sheet(cfg, fonts, config_dir, output_path)

    variants: List[Dict[str, object]] = list(cfg["variants"])
    cols = max(1, int(cfg.get("cols", 3)))
    rows = (len(variants) + cols - 1) // cols

    canvas_w = int(cfg.get("canvas_width", 2400))
    header_h = int(cfg.get("header_height", 200))
    margin_x = int(cfg.get("margin_x", 60))
    margin_bottom = int(cfg.get("margin_bottom", 50))
    col_gap = int(cfg.get("col_gap", 20))
    row_gap = int(cfg.get("row_gap", 24))

    cell_w = (canvas_w - 2 * margin_x - (cols - 1) * col_gap) // cols
    default_ratio = 1.0 if layout_mode == "grid_generic" else 1.15
    cell_h = int(cfg.get("cell_height", int(round(cell_w * default_ratio))))
    canvas_h = int(
        cfg.get(
            "canvas_height",
            header_h + rows * cell_h + max(0, rows - 1) * row_gap + margin_bottom,
        )
    )

    bg_rgb = parse_hex_color(str(cfg.get("bg_color", "#000000")))
    sheet = Image.new("RGBA", (canvas_w, canvas_h), (*bg_rgb, 255))

    # Header title
    title = str(cfg.get("title", "COLOR DESIGN OPTION"))
    if title:
        title_color = parse_hex_color(str(cfg.get("title_color", "#FFFFFF")))
        title_size = int(cfg.get("title_font_size", 112))
        title_font = ImageFont.truetype(fonts["sans"], title_size)
        draw = ImageDraw.Draw(sheet)
        tb = draw.textbbox((0, 0), title, font=title_font)
        tw = tb[2] - tb[0]
        th = tb[3] - tb[1]
        tx = canvas_w / 2.0 - tw / 2.0 - tb[0]
        ty = header_h / 2.0 - th / 2.0 - tb[1] + 6
        draw.text((tx, ty), title, font=title_font, fill=(*title_color, 255))

    slots = dict(cfg.get("text_slots", {}))
    badge_style = dict(cfg.get("badge_style", {}))
    label_color = parse_hex_color(str(cfg.get("label_color", "#F2F4F8")))
    tile_bg_rgb = parse_hex_color(str(cfg["tile_bg_color"])) if cfg.get("tile_bg_color") else None
    pair_orient = str(cfg.get("pair_orientation", "horizontal"))

    for idx, variant in enumerate(variants):
        r = idx // cols
        c = idx % cols
        cx = margin_x + c * (cell_w + col_gap)
        cy = header_h + r * (cell_h + row_gap)
        if layout_mode == "grid_generic":
            cell_im = render_generic_cell(
                variant=variant,
                cell_size=(cell_w, cell_h),
                badge_style=badge_style,
                fonts=fonts,
                config_dir=config_dir,
                label_color=label_color,
                tile_bg_rgb=tile_bg_rgb,
                pair_orientation=pair_orient,
            )
        else:
            cell_im = render_cell(
                variant=variant,
                cell_size=(cell_w, cell_h),
                slots=slots,
                badge_style=badge_style,
                fonts=fonts,
                config_dir=config_dir,
            )
        sheet.alpha_composite(cell_im, (cx, cy))

    out_dir = os.path.dirname(os.path.abspath(output_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    rgb_out = sheet.convert("RGB")
    if output_path.lower().endswith((".jpg", ".jpeg")):
        rgb_out.save(output_path, format="JPEG", quality=int(cfg.get("jpg_quality", 91)), subsampling=0, optimize=True)
    else:
        rgb_out.save(output_path, format="PNG", optimize=True)
    return canvas_w, canvas_h


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build an Amazon COLOR DESIGN OPTION sheet from variant images and a shared JSON config."
    )
    parser.add_argument("--config", required=True, help="JSON config describing layout, shared placeholders, and variants")
    parser.add_argument("--output", required=True, help="Output PNG path")
    args = parser.parse_args()

    w, h = build_option_sheet(args.config, args.output)
    print(f"Saved option sheet: {args.output} ({w}x{h})")


if __name__ == "__main__":
    main()
