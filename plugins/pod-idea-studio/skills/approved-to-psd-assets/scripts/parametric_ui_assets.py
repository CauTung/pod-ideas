#!/usr/bin/env python3
"""Parametric 300-DPI Technical UI & Geometry Asset Generator (GĐ 2 Production Only).

Implements the Dual-Engine Boundary:
  - AI handles organic form, mood, illustration & artistic texture (GĐ 1).
  - Parametric 4x-supersampled math handles pixel-exact production geometry
    aligned to vendor safe-zones (GĐ 2): thin rounded borders, multi-slot photo
    clipping masks, safe-generic music player UI & soundwave bars (ZERO Spotify
    trademarks/logos), and ticket perforations/notches.

Unicode-safe Windows I/O: uses PIL.Image for all disk reads/writes.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def parse_size(spec: str) -> Tuple[int, int]:
    parts = spec.lower().split("x")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError(f"Invalid size '{spec}', expected 'WxH'")
    w, h = int(parts[0].strip()), int(parts[1].strip())
    if w <= 0 or h <= 0:
        raise argparse.ArgumentTypeError(f"Size must be positive: '{spec}'")
    return (w, h)


def parse_box(spec: str) -> Tuple[int, int, int, int]:
    parts = [p.strip() for p in spec.split(",")]
    if len(parts) != 4:
        raise argparse.ArgumentTypeError(f"Invalid box '{spec}', expected 'x0,y0,x1,y1'")
    x0, y0, x1, y1 = (int(round(float(p))) for p in parts)
    if x1 <= x0 or y1 <= y0:
        raise argparse.ArgumentTypeError(f"Box must satisfy x1>x0 and y1>y0: '{spec}'")
    return (x0, y0, x1, y1)


def parse_hex_rgb(val: str) -> Tuple[int, int, int]:
    h = val.strip().lstrip("#")
    if len(h) != 6:
        raise ValueError(f"Expected #RRGGBB color, got: {val!r}")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def parse_color_map(spec: str) -> List[Tuple[str, Tuple[int, int, int]]]:
    """Parse 'white=#FFFFFF,black=#111215' into [(name, (r,g,b)), ...]."""
    out: List[Tuple[str, Tuple[int, int, int]]] = []
    for entry in spec.split(","):
        entry = entry.strip()
        if not entry:
            continue
        if "=" not in entry:
            raise ValueError(f"Expected name=#RRGGBB in --colors, got: {entry!r}")
        name, hex_val = entry.split("=", 1)
        out.append((name.strip(), parse_hex_rgb(hex_val)))
    if not out:
        raise ValueError("--colors cannot be empty")
    return out


def save_tinted_alpha(alpha_l: Image.Image, rgb: Tuple[int, int, int], out_path: Path) -> None:
    rgba = Image.new("RGBA", alpha_l.size, (rgb[0], rgb[1], rgb[2], 0))
    rgba.putalpha(alpha_l)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    rgba.save(out_path, "PNG", optimize=True)


def load_template_boxes(template_json: Path, inset: int = 6) -> Tuple[Tuple[int, int], List[Tuple[int, int, int, int]]]:
    data = json.loads(template_json.read_text(encoding="utf-8-sig"))
    w = int(data.get("width") or data.get("canvas", {}).get("width") or 0)
    h = int(data.get("height") or data.get("canvas", {}).get("height") or 0)
    if w <= 0 or h <= 0:
        raise ValueError(f"Could not read canvas width/height from {template_json}")

    boxes: List[Tuple[int, int, int, int]] = []
    for key in ("front_safe_zone", "back_safe_zone", "safe_zone"):
        z = data.get(key)
        if isinstance(z, (list, tuple)) and len(z) == 4:
            boxes.append((int(z[0]) + inset, int(z[1]) + inset, int(z[2]) - inset, int(z[3]) - inset))
    if not boxes and isinstance(data.get("safe_zones"), dict):
        for z in data["safe_zones"].values():
            if isinstance(z, (list, tuple)) and len(z) == 4:
                boxes.append((int(z[0]) + inset, int(z[1]) + inset, int(z[2]) - inset, int(z[3]) - inset))
    if not boxes:
        boxes.append((inset, inset, w - inset, h - inset))
    return (w, h), boxes


def apply_diecut_clip(alpha_l: Image.Image, diecut_mask_path: Optional[Path]) -> Image.Image:
    if not diecut_mask_path:
        return alpha_l
    dm = Image.open(diecut_mask_path)
    if dm.mode == "RGBA":
        m_arr = np.asarray(dm.split()[3], dtype=np.float32) / 255.0
    else:
        m_arr = np.asarray(dm.convert("L"), dtype=np.float32) / 255.0
    if m_arr.shape != (alpha_l.size[1], alpha_l.size[0]):
        dm_r = Image.fromarray((m_arr * 255.0).astype(np.uint8), mode="L").resize(alpha_l.size, Image.LANCZOS)
        m_arr = np.asarray(dm_r, dtype=np.float32) / 255.0
    a_arr = np.asarray(alpha_l, dtype=np.float32) * m_arr
    return Image.fromarray(np.clip(a_arr, 0.0, 255.0).astype(np.uint8), mode="L")


# ---------------------------------------------------------------------------
# Subcommand 1: rounded-frame
# ---------------------------------------------------------------------------

def cmd_rounded_frame(args: argparse.Namespace) -> int:
    ss = args.supersample
    if args.template_json:
        (cw, ch), boxes = load_template_boxes(args.template_json, inset=args.inset)
    else:
        if not args.canvas or not args.box:
            raise SystemExit("ERROR: Provide --template-json OR both --canvas and at least one --box.")
        cw, ch = args.canvas
        boxes = list(args.box)

    alpha_ss = Image.new("L", (cw * ss, ch * ss), 0)
    dr = ImageDraw.Draw(alpha_ss)
    sw = max(1, int(round(args.stroke * ss)))
    for x0, y0, x1, y1 in boxes:
        dr.rounded_rectangle(
            [x0 * ss, y0 * ss, x1 * ss, y1 * ss],
            radius=int(round(args.radius * ss)),
            outline=255,
            width=sw,
        )
    alpha = alpha_ss.resize((cw, ch), Image.LANCZOS)
    if args.diecut_mask:
        alpha = apply_diecut_clip(alpha, args.diecut_mask)

    for cname, rgb in parse_color_map(args.colors):
        out = args.out_dir / f"{args.prefix}_{cname}.png"
        save_tinted_alpha(alpha, rgb, out)
        print(f"[FRAME] Saved {out.name} ({cw}x{ch}, stroke={args.stroke}px, r={args.radius}px)")
    return 0


# ---------------------------------------------------------------------------
# Subcommand 2: photo-masks
# ---------------------------------------------------------------------------

def cmd_photo_masks(args: argparse.Namespace) -> int:
    ss = args.supersample
    cw, ch = args.canvas
    x0, y0, x1, y1 = args.box
    bw, bh = x1 - x0, y1 - y0
    g = args.gutter
    r = args.radius

    layouts: Dict[int, Tuple[int, int]] = {
        1: (1, 1),
        2: (2, 1) if bw >= bh else (1, 2),
        4: (2, 2),
        6: (3, 2) if bw >= bh else (2, 3),
    }
    cols, rows = layouts[args.layout]
    cell_w = (bw - (cols - 1) * g) / float(cols)
    cell_h = (bh - (rows - 1) * g) / float(rows)

    slot_idx = 0
    for row in range(rows):
        for col in range(cols):
            slot_idx += 1
            sx0 = int(round(x0 + col * (cell_w + g)))
            sy0 = int(round(y0 + row * (cell_h + g)))
            sx1 = int(round(sx0 + cell_w))
            sy1 = int(round(sy0 + cell_h))

            alpha_ss = Image.new("L", (cw * ss, ch * ss), 0)
            dr = ImageDraw.Draw(alpha_ss)
            dr.rounded_rectangle(
                [sx0 * ss, sy0 * ss, sx1 * ss, sy1 * ss],
                radius=int(round(r * ss)),
                fill=255,
            )
            alpha = alpha_ss.resize((cw, ch), Image.LANCZOS)
            if args.diecut_mask:
                alpha = apply_diecut_clip(alpha, args.diecut_mask)

            name = (
                f"{args.prefix}.png"
                if args.layout == 1
                else f"{args.prefix}_{args.layout}photos_{slot_idx}.png"
            )
            out = args.out_dir / name
            save_tinted_alpha(alpha, (255, 255, 255), out)
            print(f"[MASK]  Saved {out.name} slot={slot_idx}/{args.layout} box=({sx0},{sy0},{sx1},{sy1})")
    return 0


# ---------------------------------------------------------------------------
# Subcommand 3: music-player-ui (safe-generic, ZERO Spotify trademark/logo)
# ---------------------------------------------------------------------------

def _draw_controls_alpha(cw: int, ch: int, box: Tuple[int, int, int, int], ss: int) -> Image.Image:
    x0, y0, x1, y1 = box
    bw = x1 - x0
    bh = y1 - y0
    alpha_ss = Image.new("L", (cw * ss, ch * ss), 0)
    dr = ImageDraw.Draw(alpha_ss)

    # Progress bar near top 20% of box
    bar_y = int(round((y0 + bh * 0.20) * ss))
    bar_h = max(2, int(round(max(3.0, bh * 0.045) * ss)))
    bx0 = int(round(x0 * ss))
    bx1 = int(round(x1 * ss))
    prog_x = int(round((x0 + bw * 0.36) * ss))

    # Track (dimmer alpha) + elapsed (full alpha) + knob
    dr.rounded_rectangle([bx0, bar_y - bar_h // 2, bx1, bar_y + bar_h // 2], radius=bar_h, fill=110)
    dr.rounded_rectangle([bx0, bar_y - bar_h // 2, prog_x, bar_y + bar_h // 2], radius=bar_h, fill=255)
    knob_r = int(round(bar_h * 1.9))
    dr.ellipse([prog_x - knob_r, bar_y - knob_r, prog_x + knob_r, bar_y + knob_r], fill=255)

    # Center transport icons row near 68% height
    cy = (y0 + bh * 0.68) * ss
    cx = (x0 + bw * 0.50) * ss
    play_r = min(bh * 0.25, bw * 0.055) * ss
    dr.ellipse([cx - play_r, cy - play_r, cx + play_r, cy + play_r], fill=255)
    # Pause cutout bars (clean modern universal icon)
    pw = play_r * 0.20
    ph = play_r * 0.72
    pg = play_r * 0.20
    dr.rounded_rectangle([cx - pg - pw, cy - ph * 0.5, cx - pg, cy + ph * 0.5], radius=max(1, pw * 0.4), fill=0)
    dr.rounded_rectangle([cx + pg, cy - ph * 0.5, cx + pg + pw, cy + ph * 0.5], radius=max(1, pw * 0.4), fill=0)

    # Prev / Next skip icons
    gap = play_r * 2.15
    tri_s = play_r * 0.55
    stroke = max(2, int(round(play_r * 0.14)))

    # Prev
    px = cx - gap
    dr.polygon([(px - tri_s * 0.65, cy), (px + tri_s * 0.55, cy - tri_s * 0.65), (px + tri_s * 0.55, cy + tri_s * 0.65)], fill=255)
    dr.rectangle([px - tri_s * 0.85, cy - tri_s * 0.65, px - tri_s * 0.62, cy + tri_s * 0.65], fill=255)

    # Next
    nx = cx + gap
    dr.polygon([(nx + tri_s * 0.65, cy), (nx - tri_s * 0.55, cy - tri_s * 0.65), (nx - tri_s * 0.55, cy + tri_s * 0.65)], fill=255)
    dr.rectangle([nx + tri_s * 0.62, cy - tri_s * 0.65, nx + tri_s * 0.85, cy + tri_s * 0.65], fill=255)

    # Outer icons: Heart outline (left) & Repeat arrows (right)
    outer_gap = play_r * 4.2
    hx = cx - outer_gap
    hs = play_r * 0.042
    pts = []
    for i in range(60):
        t = (2.0 * math.pi * i) / 60.0
        tx = 16.0 * (math.sin(t) ** 3) * hs
        ty = -(13.0 * math.cos(t) - 5.0 * math.cos(2 * t) - 2.0 * math.cos(3 * t) - math.cos(4 * t)) * hs
        pts.append((hx + tx, cy + ty))
    dr.line(pts + [pts[0]], fill=255, width=stroke, joint="curve")

    rx = cx + outer_gap
    rr_w = play_r * 0.68
    rr_h = play_r * 0.44
    dr.rounded_rectangle([rx - rr_w, cy - rr_h, rx + rr_w, cy + rr_h], radius=rr_h * 0.65, outline=255, width=stroke)

    return alpha_ss.resize((cw, ch), Image.LANCZOS)


def _draw_soundwave_alpha(cw: int, ch: int, box: Tuple[int, int, int, int], ss: int) -> Image.Image:
    """Safe-generic headphone circle icon + symmetric audio soundwave bars (ZERO Spotify logo)."""
    x0, y0, x1, y1 = box
    bw = x1 - x0
    bh = y1 - y0
    alpha_ss = Image.new("L", (cw * ss, ch * ss), 0)
    dr = ImageDraw.Draw(alpha_ss)

    cy = (y0 + bh * 0.5) * ss
    icon_r = (bh * 0.44) * ss
    icx = (x0 + bh * 0.48) * ss
    stroke = max(2, int(round(icon_r * 0.16)))

    # Safe-generic headphone badge (outer circle + headband arc + earcups)
    dr.ellipse([icx - icon_r, cy - icon_r, icx + icon_r, cy + icon_r], outline=255, width=stroke)
    arc_r = icon_r * 0.48
    dr.arc([icx - arc_r, cy - arc_r * 1.05, icx + arc_r, cy + arc_r * 0.95], start=180, end=360, fill=255, width=max(2, stroke))
    cup_w = arc_r * 0.34
    cup_h = arc_r * 0.58
    dr.rounded_rectangle([icx - arc_r - cup_w * 0.3, cy - cup_h * 0.15, icx - arc_r + cup_w * 0.7, cy + cup_h * 0.85], radius=cup_w * 0.4, fill=255)
    dr.rounded_rectangle([icx + arc_r - cup_w * 0.7, cy - cup_h * 0.15, icx + arc_r + cup_w * 0.3, cy + cup_h * 0.85], radius=cup_w * 0.4, fill=255)

    # Symmetric waveform bars to the right of badge
    heights = [
        0.22, 0.42, 0.68, 0.35, 0.82, 0.52, 0.95, 0.60, 0.32, 0.74,
        0.88, 0.45, 0.64, 0.92, 0.50, 0.30, 0.78, 0.58, 0.40, 0.24,
    ]
    bars_x0 = icx + icon_r * 1.38
    bars_x1 = x1 * ss
    span = max(10.0, bars_x1 - bars_x0)
    n = len(heights)
    step = span / float(n)
    bar_w = max(2.0, step * 0.54)
    max_h = (bh * 0.78) * ss
    for i, frac in enumerate(heights):
        bx = bars_x0 + i * step + (step - bar_w) * 0.5
        bh_px = max(bar_w * 1.1, max_h * frac)
        dr.rounded_rectangle([bx, cy - bh_px * 0.5, bx + bar_w, cy + bh_px * 0.5], radius=bar_w * 0.5, fill=255)

    return alpha_ss.resize((cw, ch), Image.LANCZOS)


def cmd_music_player_ui(args: argparse.Namespace) -> int:
    cw, ch = args.canvas
    ss = args.supersample
    colors = parse_color_map(args.colors)
    if args.bar_box:
        ctrl_alpha = _draw_controls_alpha(cw, ch, args.bar_box, ss)
        for cname, rgb in colors:
            out = args.out_dir / f"player_controls_{cname}.png"
            save_tinted_alpha(ctrl_alpha, rgb, out)
            print(f"[UI]    Saved {out.name} ({cw}x{ch})")
    if args.wave_box:
        wave_alpha = _draw_soundwave_alpha(cw, ch, args.wave_box, ss)
        for cname, rgb in colors:
            out = args.out_dir / f"soundwave_code_{cname}.png"
            save_tinted_alpha(wave_alpha, rgb, out)
            print(f"[WAVE]  Saved {out.name} ({cw}x{ch})")
    if not args.bar_box and not args.wave_box:
        raise SystemExit("ERROR: Provide --bar-box and/or --wave-box.")
    return 0


# ---------------------------------------------------------------------------
# Subcommand 4: ticket-perforation
# ---------------------------------------------------------------------------

def cmd_ticket_perforation(args: argparse.Namespace) -> int:
    cw, ch = args.canvas
    ss = args.supersample
    y0, y1 = (int(round(float(p))) for p in args.y_range.split(","))
    sx = args.split_x * ss

    perf_ss = Image.new("L", (cw * ss, ch * ss), 0)
    dr = ImageDraw.Draw(perf_ss)
    dash = args.dash_px * ss
    gap = args.gap_px * ss
    sw = max(1, int(round(args.stroke * ss)))
    cur_y = y0 * ss
    end_y = y1 * ss
    while cur_y < end_y:
        dr.line([(sx, cur_y), (sx, min(end_y, cur_y + dash))], fill=255, width=sw)
        cur_y += dash + gap
    perf_alpha = perf_ss.resize((cw, ch), Image.LANCZOS)

    notch_alpha = None
    if args.notch_r > 0:
        n_ss = Image.new("L", (cw * ss, ch * ss), 0)
        ndr = ImageDraw.Draw(n_ss)
        nr = args.notch_r * ss
        for ny in (y0 * ss, y1 * ss):
            ndr.ellipse([sx - nr, ny - nr, sx + nr, ny + nr], fill=255)
        notch_alpha = n_ss.resize((cw, ch), Image.LANCZOS)

    for cname, rgb in parse_color_map(args.colors):
        p_out = args.out_dir / f"perforation_{cname}.png"
        save_tinted_alpha(perf_alpha, rgb, p_out)
        print(f"[PERF]  Saved {p_out.name} ({cw}x{ch})")
        if notch_alpha is not None:
            n_out = args.out_dir / f"notches_{cname}.png"
            save_tinted_alpha(notch_alpha, rgb, n_out)
            print(f"[NOTCH] Saved {n_out.name} ({cw}x{ch})")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate 4x-supersampled 300-DPI technical UI & geometry RGBA assets for GĐ 2 PSD production."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_fr = sub.add_parser("rounded-frame", help="Crisp rounded border frame(s) from box or template_info.json")
    p_fr.add_argument("--canvas", type=parse_size, default=None)
    p_fr.add_argument("--box", type=parse_box, action="append", default=[])
    p_fr.add_argument("--template-json", type=Path, default=None)
    p_fr.add_argument("--inset", type=int, default=6)
    p_fr.add_argument("--radius", type=float, default=32.0)
    p_fr.add_argument("--stroke", type=float, default=2.4)
    p_fr.add_argument("--colors", default="white=#FFFFFF,black=#111215")
    p_fr.add_argument("--diecut-mask", type=Path, default=None)
    p_fr.add_argument("--prefix", default="card_frame")
    p_fr.add_argument("--supersample", type=int, default=4)
    p_fr.add_argument("--out-dir", type=Path, required=True)
    p_fr.set_defaults(func=cmd_rounded_frame)

    p_pm = sub.add_parser("photo-masks", help="Clipped photo slot mask PNGs (1/2/4/6 layouts)")
    p_pm.add_argument("--canvas", type=parse_size, required=True)
    p_pm.add_argument("--box", type=parse_box, required=True)
    p_pm.add_argument("--layout", type=int, choices=(1, 2, 4, 6), default=1)
    p_pm.add_argument("--gutter", type=int, default=6)
    p_pm.add_argument("--radius", type=float, default=24.0)
    p_pm.add_argument("--diecut-mask", type=Path, default=None)
    p_pm.add_argument("--prefix", default="photo_mask")
    p_pm.add_argument("--supersample", type=int, default=4)
    p_pm.add_argument("--out-dir", type=Path, required=True)
    p_pm.set_defaults(func=cmd_photo_masks)

    p_mp = sub.add_parser("music-player-ui", help="Safe-generic player controls + headphone soundwave bar (ZERO Spotify IP)")
    p_mp.add_argument("--canvas", type=parse_size, required=True)
    p_mp.add_argument("--bar-box", type=parse_box, default=None)
    p_mp.add_argument("--wave-box", type=parse_box, default=None)
    p_mp.add_argument("--colors", default="white=#FFFFFF,black=#111215")
    p_mp.add_argument("--supersample", type=int, default=4)
    p_mp.add_argument("--out-dir", type=Path, required=True)
    p_mp.set_defaults(func=cmd_music_player_ui)

    p_tp = sub.add_parser("ticket-perforation", help="Dashed ticket perforation line & optional edge notches")
    p_tp.add_argument("--canvas", type=parse_size, required=True)
    p_tp.add_argument("--split-x", type=int, required=True)
    p_tp.add_argument("--y-range", required=True, help="y0,y1 vertical range")
    p_tp.add_argument("--dash-px", type=int, default=12)
    p_tp.add_argument("--gap-px", type=int, default=10)
    p_tp.add_argument("--stroke", type=float, default=2.5)
    p_tp.add_argument("--notch-r", type=int, default=22)
    p_tp.add_argument("--colors", default="white=#FFFFFF,black=#111215")
    p_tp.add_argument("--supersample", type=int, default=4)
    p_tp.add_argument("--out-dir", type=Path, required=True)
    p_tp.set_defaults(func=cmd_ticket_perforation)

    return parser


def main() -> int:
    args = build_parser().parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
