"""Read-only inspector for vendor print templates (.tif/.tiff with Tag 37724, or .psd).

Extracts:
  - Canvas size, DPI, color mode, and full layer metadata into a clean JSON schema
    (supporting BOTH little-endian `MIB8`/`ryaL` and big-endian `8BIM`/`Layr` blocks
    inside TIFF Tag 37724 `ImageSourceData`).
  - Detected geometry: horizontal/vertical divider lines, die-cut box candidates,
    cyan safe-zone candidates, and front/back side labels.
  - Optional transparent RGBA `guides_overlay.png` isolating die-cut, safe-zone,
    and divider strokes while stripping vendor instruction text.
  - Optional pixel-accurate interior die-cut masks (`--diecut-masks-out`) flood-filled
    strictly inside the vendor purple/violet die-cut stroke (zero overflow outside cut line).
  - Optional blank material preview PNGs (black, silver, gold, rose_gold, white, kraft,
    burgundy_satin, espresso_satin, parchment_cream, matte_white) aligned exactly to
    detected (or overridden) die-cut regions.
"""

import argparse
from collections import deque
import json
import re
import struct
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw


SIDE_TOKEN_RE = re.compile(r"\b(front|back|inside|outside|left|right|top|bottom)\b", re.IGNORECASE)
INSTRUCTION_NAME_RE = re.compile(
    r"(note|ch[uú]\s*[yý]|product:|overall|die[\s\-]?cut:|đường\s*cắt|safe\s*zone:|vùng\s*an\s*toàn)",
    re.IGNORECASE,
)

MATERIAL_PRESETS: Dict[str, Dict[str, Any]] = {
    "black": {"base": (20, 20, 22), "highlight": (54, 56, 62), "brushed": True, "noise": 4.5, "seed": 11},
    "silver": {"base": (192, 196, 202), "highlight": (236, 239, 244), "brushed": True, "noise": 4.5, "seed": 22},
    "gold": {"base": (202, 168, 96), "highlight": (242, 219, 158), "brushed": True, "noise": 4.5, "seed": 33},
    "rose_gold": {"base": (198, 146, 134), "highlight": (238, 204, 194), "brushed": True, "noise": 4.2, "seed": 44},
    "white": {"base": (240, 240, 242), "highlight": (252, 252, 253), "brushed": False, "noise": 1.8, "seed": 55},
    "kraft": {"base": (176, 142, 102), "highlight": (198, 166, 126), "brushed": False, "noise": 5.5, "seed": 66},
    "burgundy_satin": {"base": (128, 20, 36), "highlight": (158, 30, 48), "brushed": True, "noise": 2.8, "seed": 77},
    "espresso_satin": {"base": (44, 26, 17), "highlight": (66, 42, 29), "brushed": True, "noise": 2.8, "seed": 88},
    "parchment_cream": {"base": (240, 231, 217), "highlight": (249, 243, 232), "brushed": False, "noise": 2.0, "seed": 99},
    "matte_white": {"base": (245, 244, 240), "highlight": (253, 252, 250), "brushed": False, "noise": 1.6, "seed": 105},
}


def configure_utf8_stdio() -> None:
    """Reconfigure stdout/stderr to UTF-8 so Vietnamese text prints safely."""
    for stream in (sys.stdout, sys.stderr):
        reconf = getattr(stream, "reconfigure", None)
        if callable(reconf):
            try:
                reconf(encoding="utf-8", errors="replace")
            except Exception:
                pass


def parse_boxes_override(spec: str) -> List[List[int]]:
    """Parse 'x0,y0,x1,y1;x0,y0,x1,y1' into list of [x0, y0, x1, y1]."""
    boxes: List[List[int]] = []
    for chunk in spec.split(";"):
        chunk = chunk.strip()
        if not chunk:
            continue
        vals = [int(v.strip()) for v in chunk.split(",")]
        if len(vals) != 4:
            raise argparse.ArgumentTypeError(f"Invalid box '{chunk}', expected 'x0,y0,x1,y1'")
        boxes.append(vals)
    return boxes


def _rational_to_float(val: Any) -> Optional[float]:
    if val is None:
        return None
    if isinstance(val, tuple) and len(val) == 2:
        num, den = float(val[0]), float(val[1])
        return num / den if den != 0 else None
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def _parse_tag37724_layers(raw: bytes, byteorder: str) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Parse Photoshop Layer Info records from TIFF Tag 37724 (`ImageSourceData`)."""
    bo = byteorder if byteorder in ("<", ">") else ">"
    sig_8bim = b"8BIM" if bo == ">" else b"MIB8"
    sig_candidates = (
        (b"Layr", b"Lr16", b"Lr32") if bo == ">" else (b"ryaL", b"61rL", b"23rL")
    )
    key_luni = b"luni" if bo == ">" else b"inul"
    key_lsct = b"lsct" if bo == ">" else b"tcsl"
    key_tysh = b"TySh" if bo == ">" else b"hSyT"

    meta: Dict[str, Any] = {
        "has_tag_37724": True,
        "byteorder": bo,
        "block_tag": None,
        "block_length": 0,
        "layer_count_raw": 0,
    }

    pos = -1
    matched_key = None
    for lk in sig_candidates:
        idx = raw.find(sig_8bim + lk)
        if idx != -1:
            pos = idx
            matched_key = lk
            break

    if pos == -1 or matched_key is None:
        meta["note"] = "No Layr/Lr16/Lr32 block found inside Tag 37724."
        return [], meta

    meta["block_tag"] = matched_key.decode("ascii", errors="replace")
    pos += 8
    if pos + 6 > len(raw):
        return [], meta

    block_len = struct.unpack(bo + "I", raw[pos : pos + 4])[0]
    pos += 4
    layer_count_raw = struct.unpack(bo + "h", raw[pos : pos + 2])[0]
    pos += 2
    meta["block_length"] = int(block_len)
    meta["layer_count_raw"] = int(layer_count_raw)

    layers: List[Dict[str, Any]] = []
    n_layers = abs(layer_count_raw)
    for idx in range(n_layers):
        if pos + 18 > len(raw):
            break
        top, left, bottom, right, nch = struct.unpack(bo + "iiiiH", raw[pos : pos + 18])
        pos += 18
        if pos + nch * 6 + 16 > len(raw):
            break
        pos += nch * 6

        _bsig, bkey, opacity, clipping, flags, _filler = struct.unpack("4s4sBBBB", raw[pos : pos + 12])
        pos += 12
        extra_len = struct.unpack(bo + "I", raw[pos : pos + 4])[0]
        pos += 4
        extra_end = min(len(raw), pos + extra_len)

        # Mask data
        if pos + 4 <= extra_end:
            mask_len = struct.unpack(bo + "I", raw[pos : pos + 4])[0]
            pos = min(extra_end, pos + 4 + mask_len)
        # Blending ranges
        if pos + 4 <= extra_end:
            br_len = struct.unpack(bo + "I", raw[pos : pos + 4])[0]
            pos = min(extra_end, pos + 4 + br_len)
        # Pascal layer name (padded to multiple of 4 bytes)
        pascal_name = ""
        if pos < extra_end:
            nlen = raw[pos]
            name_end = min(extra_end, pos + 1 + nlen)
            pascal_name = raw[pos + 1 : name_end].decode("latin1", errors="replace")
            pos = min(extra_end, pos + ((nlen + 1 + 3) // 4) * 4)

        # Scan Additional Layer Information sub-blocks conservatively
        unicode_name: Optional[str] = None
        section_divider_type: Optional[int] = None
        is_type = False
        sub_pos = pos
        while sub_pos + 12 <= extra_end:
            ssig = raw[sub_pos : sub_pos + 4]
            if ssig not in (sig_8bim, b"8BIM", b"MIB8", b"8B64", b"46B8"):
                # Try 2-byte alignment nudge once before stopping
                if sub_pos + 14 <= extra_end and raw[sub_pos + 2 : sub_pos + 6] in (sig_8bim, b"8BIM", b"MIB8"):
                    sub_pos += 2
                    continue
                break
            skey = raw[sub_pos + 4 : sub_pos + 8]
            slen = struct.unpack(bo + "I", raw[sub_pos + 8 : sub_pos + 12])[0]
            data_start = sub_pos + 12
            data_end = data_start + slen
            if data_end > extra_end:
                break
            sdata = raw[data_start:data_end]

            if skey == key_luni and len(sdata) >= 4:
                char_count = struct.unpack(bo + "I", sdata[0:4])[0]
                byte_count = char_count * 2
                if 4 + byte_count <= len(sdata) and char_count < 1024:
                    enc = "utf-16-be" if bo == ">" else "utf-16-le"
                    try:
                        cand = sdata[4 : 4 + byte_count].decode(enc, errors="ignore").rstrip("\x00")
                        # Guard against mis-endianness garbage
                        if cand and sum(1 for c in cand if ord(c) < 32 and c not in "\t\r\n") == 0:
                            unicode_name = cand
                    except Exception:
                        pass
            elif skey == key_lsct and len(sdata) >= 4:
                section_divider_type = int(struct.unpack(bo + "I", sdata[0:4])[0])
            elif skey == key_tysh:
                is_type = True

            # Advance aligned to 4 bytes (some writers pad to 2; loop handles nudge)
            step = ((slen + 3) // 4) * 4
            sub_pos = data_start + step

        final_name = unicode_name if unicode_name else pascal_name
        if section_divider_type in (1, 2):
            kind = "group"
        elif section_divider_type == 3 or final_name == "</Layer group>":
            kind = "group_divider"
        elif is_type:
            kind = "type"
        else:
            kind = "pixel"

        w_l = int(right - left)
        h_l = int(bottom - top)
        layers.append({
            "index": idx,
            "name": final_name,
            "kind": kind,
            "bbox": [int(left), int(top), int(right), int(bottom)],
            "width": w_l,
            "height": h_l,
            "visible": not bool(flags & 2),
            "clipping": bool(clipping),
            "opacity": int(opacity),
            "blend_key": bkey.decode("ascii", errors="replace"),
        })
        pos = extra_end

    return layers, meta


def inspect_tiff(path: Path) -> Dict[str, Any]:
    """Read TIFF geometry, DPI, and Tag 37724 layer list (read-only)."""
    import tifffile  # type: ignore

    with tifffile.TiffFile(str(path)) as tif:
        page = tif.pages[0]
        shape = page.shape
        height, width = int(shape[0]), int(shape[1])
        xres = _rational_to_float(page.tags["XResolution"].value) if "XResolution" in page.tags else None
        yres = _rational_to_float(page.tags["YResolution"].value) if "YResolution" in page.tags else None
        res_unit = int(page.tags["ResolutionUnit"].value) if "ResolutionUnit" in page.tags else 2

        if res_unit == 3:  # pixels per centimeter -> DPI
            dpi_x = round(xres * 2.54, 2) if xres is not None else None
            dpi_y = round(yres * 2.54, 2) if yres is not None else None
        else:  # unit 2 = inch (or default)
            dpi_x = round(xres, 2) if xres is not None else None
            dpi_y = round(yres, 2) if yres is not None else None

        photometric = str(page.photometric.name) if hasattr(page.photometric, "name") else str(page.photometric)
        tag37724 = page.tags.get(37724)
        if tag37724 is not None:
            raw = bytes(tag37724.value)
            layers, tag_meta = _parse_tag37724_layers(raw, tif.byteorder)
        else:
            layers = []
            tag_meta = {"has_tag_37724": False, "note": "Flat TIFF (no Tag 37724 ImageSourceData)."}

    return {
        "file": str(path),
        "format": "TIFF",
        "width": width,
        "height": height,
        "dpi_x": dpi_x,
        "dpi_y": dpi_y,
        "color_mode": photometric,
        "bit_depth": int(page.dtype.itemsize * 8),
        "layer_source": tag_meta,
        "layers": layers,
    }


def _flatten_psd_layers(container: Any, out: List[Dict[str, Any]], depth: int = 0) -> None:
    for layer in container:
        kind_raw = str(getattr(layer, "kind", "") or "").lower()
        is_grp = getattr(layer, "is_group", lambda: False)() or kind_raw == "group"
        kind = "group" if is_grp else (kind_raw or "pixel")
        bbox = getattr(layer, "bbox", (0, 0, 0, 0))
        l, t, r, b = int(bbox[0]), int(bbox[1]), int(bbox[2]), int(bbox[3])
        entry: Dict[str, Any] = {
            "index": len(out),
            "name": str(getattr(layer, "name", "") or ""),
            "kind": kind,
            "depth": depth,
            "bbox": [l, t, r, b],
            "width": r - l,
            "height": b - t,
            "visible": bool(getattr(layer, "visible", True)),
            "clipping": bool(getattr(layer, "clipping", False)),
            "opacity": int(getattr(layer, "opacity", 255)),
        }
        if kind == "type":
            entry["text"] = str(getattr(layer, "text", "") or "").replace("\r", "\n")
        out.append(entry)
        if is_grp:
            _flatten_psd_layers(layer, out, depth + 1)


def inspect_psd(path: Path) -> Dict[str, Any]:
    """Read PSD geometry, DPI, and recursive layer list (read-only)."""
    from psd_tools import PSDImage  # type: ignore

    psd = PSDImage.open(str(path))
    dpi_x = dpi_y = None
    try:
        ri = psd.image_resources.get_data(1005)
        if ri is not None:
            hx = float(getattr(ri, "horizontal", 0))
            hy = float(getattr(ri, "vertical", hx))
            dpi_x = round(hx / 65536.0, 2) if hx > 10000 else round(hx, 2)
            dpi_y = round(hy / 65536.0, 2) if hy > 10000 else round(hy, 2)
    except Exception:
        pass

    layers: List[Dict[str, Any]] = []
    _flatten_psd_layers(psd, layers)

    cm_raw = getattr(psd, "color_mode", "UNKNOWN")
    cm_map = {0: "BITMAP", 1: "GRAYSCALE", 2: "INDEXED", 3: "RGB", 4: "CMYK", 7: "MULTICHANNEL", 8: "DUOTONE", 9: "LAB"}
    try:
        color_mode = cm_map.get(int(cm_raw), str(getattr(cm_raw, "name", cm_raw)))
    except Exception:
        color_mode = str(getattr(cm_raw, "name", cm_raw))

    return {
        "file": str(path),
        "format": "PSD",
        "width": int(psd.width),
        "height": int(psd.height),
        "dpi_x": dpi_x,
        "dpi_y": dpi_y,
        "color_mode": color_mode,
        "bit_depth": int(getattr(psd, "depth", 0) or 0),
        "layer_source": {"has_tag_37724": False, "source": "psd-tools"},
        "layers": layers,
    }


def detect_regions(info: Dict[str, Any], rgb_arr: Optional[np.ndarray]) -> Dict[str, Any]:
    """Detect dividers, die-cut boxes, safe-zones, and side labels from parsed layers & image."""
    w, h = info["width"], info["height"]
    canvas_area = float(w * h)
    layers = info["layers"]

    dividers: List[Dict[str, Any]] = []
    die_cuts: List[Dict[str, Any]] = []
    seen_diecut_boxes = set()
    side_labels: List[Dict[str, Any]] = []
    safe_zone_layers: List[Dict[str, Any]] = []

    for lyr in layers:
        l, t, r, b = lyr["bbox"]
        lw, lh = r - l, b - t
        if lw <= 0 or lh <= 0:
            continue
        name = lyr["name"]
        kind = lyr["kind"]
        vis = lyr["visible"]

        # Side labels (front / back / etc.)
        if SIDE_TOKEN_RE.search(name) and len(name.strip()) <= 24:
            side_labels.append({"name": name.strip(), "bbox": [l, t, r, b], "visible": vis})

        if "safe" in name.lower() or "an toàn" in name.lower():
            safe_zone_layers.append({"name": name.strip(), "bbox": [l, t, r, b], "visible": vis})

        if not vis:
            continue

        # Divider lines
        if lw >= 0.85 * w and lh <= 8:
            dividers.append({"orientation": "horizontal", "name": name, "bbox": [l, t, r, b]})
            continue
        if lh >= 0.85 * h and lw <= 8:
            dividers.append({"orientation": "vertical", "name": name, "bbox": [l, t, r, b]})
            continue

        # Die-cut candidate boxes: inset within canvas bounds, substantial area, not text/background/group/clip
        if kind in ("group", "group_divider", "type") or lyr.get("clipping"):
            continue
        if name.strip().lower().startswith("background"):
            continue
        if l < 0 or t < 0 or r > w or b > h:
            continue
        area = float(lw * lh)
        is_inset = l > 0 or t > 0 or r < w or b < h
        if is_inset and area >= 0.15 * canvas_area and area < 0.90 * canvas_area:
            key = (l, t, r, b)
            if key not in seen_diecut_boxes:
                seen_diecut_boxes.add(key)
                die_cuts.append({"name": name, "bbox": [l, t, r, b], "width": lw, "height": lh})

    # When divider lines split the canvas into multiple sides (e.g. front/back),
    # exclude multi-side container boxes that cross straight across a divider.
    if dividers and len(die_cuts) > 1:
        filtered: List[Dict[str, Any]] = []
        for cand in die_cuts:
            l, t, r, b = cand["bbox"]
            crosses = False
            for div in dividers:
                dl, dt, dr, db = div["bbox"]
                if div["orientation"] == "horizontal" and t < dt - 8 and b > db + 8:
                    crosses = True
                    break
                if div["orientation"] == "vertical" and l < dl - 8 and r > dr + 8:
                    crosses = True
                    break
            if not crosses:
                filtered.append(cand)
        if filtered:
            die_cuts = filtered

    die_cuts.sort(key=lambda d: (d["bbox"][1], d["bbox"][0]))

    # Detect cyan safe-zone dashed rectangles inside each die-cut box from composite image
    safe_zone_boxes: List[Dict[str, Any]] = []
    if rgb_arr is not None:
        ri = rgb_arr.astype(np.int16)
        cyan = (ri[:, :, 2] - ri[:, :, 0] > 55) & (ri[:, :, 1] - ri[:, :, 0] > 35) & (ri[:, :, 2] > 135)
        search_regions = [d["bbox"] for d in die_cuts] if die_cuts else [[0, 0, w, h]]
        for idx, (x0, y0, x1, y1) in enumerate(search_regions):
            roi = cyan[max(0, y0) : min(h, y1), max(0, x0) : min(w, x1)]
            rw_roi, rh_roi = roi.shape[1], roi.shape[0]
            if rw_roi <= 0 or rh_roi <= 0:
                continue
            # Filter to rows/cols with enough cyan pixels to represent border segments
            row_hits = np.where(roi.sum(axis=1) > max(12, int(rw_roi * 0.08)))[0]
            col_hits = np.where(roi.sum(axis=0) > max(12, int(rh_roi * 0.08)))[0]
            if row_hits.size >= 2 and col_hits.size >= 2:
                sx0 = x0 + int(col_hits.min())
                sy0 = y0 + int(row_hits.min())
                sx1 = x0 + int(col_hits.max()) + 1
                sy1 = y0 + int(row_hits.max()) + 1
                safe_zone_boxes.append({
                    "region_index": idx,
                    "bbox": [sx0, sy0, sx1, sy1],
                    "width": sx1 - sx0,
                    "height": sy1 - sy0,
                })

    return {
        "divider_lines": dividers,
        "die_cut_candidates": die_cuts,
        "safe_zone_candidates": safe_zone_boxes,
        "safe_zone_layers": safe_zone_layers,
        "side_labels": side_labels,
    }


def extract_guides_overlay(
    rgb_arr: np.ndarray,
    info: Dict[str, Any],
    regions: Dict[str, Any],
    die_cut_boxes: List[List[int]],
    out_path: Path,
    guide_band_px: int = 55,
) -> int:
    """Save transparent RGBA guides overlay containing only die-cut, safe-zone, and divider lines."""
    h, w, _ = rgb_arr.shape
    arr = rgb_arr.astype(np.int16)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # Violet/purple/magenta die-cut lines
    is_violet = (b - g > 20) & (r - g > 12) & (b < 190) & (r < 175) & (g < 125)
    # Cyan safe-zone dashed lines
    is_cyan = (b - r > 55) & (g - r > 35) & (b > 135)
    # Suppress orange/red instruction text/logos
    is_orange = (r - b > 60) & (r > 160)

    # Divider lines from detected layers
    is_divider = np.zeros((h, w), dtype=bool)
    for div in regions.get("divider_lines", []):
        x0, y0, x1, y1 = div["bbox"]
        is_divider[max(0, y0) : min(h, y1), max(0, x0) : min(w, x1)] = True

    mask = (is_violet | is_cyan | is_divider) & ~is_orange

    # Mask out interior text/note/side-label layer bboxes
    for lyr in info.get("layers", []):
        name = lyr["name"]
        if lyr["kind"] == "type" or INSTRUCTION_NAME_RE.search(name) or (
            SIDE_TOKEN_RE.search(name) and len(name.strip()) <= 24
        ):
            x0, y0, x1, y1 = lyr["bbox"]
            if x1 > x0 and y1 > y0:
                mask[max(0, y0) : min(h, y1), max(0, x0) : min(w, x1)] = False

    # Keep only outer frame bands of die-cut boxes so interior artwork never leaks in
    if guide_band_px > 0 and die_cut_boxes:
        for x0, y0, x1, y1 in die_cut_boxes:
            ix0 = max(0, x0 + guide_band_px)
            iy0 = max(0, y0 + guide_band_px)
            ix1 = min(w, x1 - guide_band_px)
            iy1 = min(h, y1 - guide_band_px)
            if ix1 > ix0 and iy1 > iy0:
                mask[iy0:iy1, ix0:ix1] = False

    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    v_sel = is_violet & mask
    c_sel = is_cyan & mask
    rgba[v_sel] = (148, 68, 212, 230)
    rgba[c_sel] = (0, 190, 235, 220)
    rgba[is_divider] = (255, 80, 80, 200)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgba, mode="RGBA").save(out_path, "PNG")
    nonzero = int((rgba[:, :, 3] > 0).sum())
    print(f"[GUIDES] Saved {out_path} ({w}x{h}, nonzero px={nonzero})")
    return nonzero


def _detect_violet_barrier(img_arr: np.ndarray) -> np.ndarray:
    """Return boolean mask of purple/violet die-cut stroke pixels from RGB or RGBA array."""
    arr = img_arr.astype(np.int16)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    is_violet = (b - g > 20) & (r - g > 12) & (g < 130) & (b > 95) & (r > 80)
    if img_arr.shape[2] >= 4:
        is_violet = is_violet & (img_arr[:, :, 3] > 100)
    return is_violet


def _flood_fill_interior(barrier: np.ndarray, y0: int, y1: int, seed_xy: Tuple[int, int]) -> np.ndarray:
    """BFS flood-fill strictly inside barrier within [y0:y1]. Raises RuntimeError on edge leak."""
    sub = barrier[y0:y1]
    sh, sw = sub.shape
    sx = max(0, min(sw - 1, seed_xy[0]))
    sy = max(0, min(sh - 1, seed_xy[1] - y0))
    if sub[sy, sx]:
        # Nudge slightly if seed landed on a stroke pixel
        found = False
        for dy in range(-12, 13, 3):
            for dx in range(-12, 13, 3):
                ny, nx = sy + dy, sx + dx
                if 0 <= ny < sh and 0 <= nx < sw and not sub[ny, nx]:
                    sy, sx = ny, nx
                    found = True
                    break
            if found:
                break
        if not found:
            raise RuntimeError(f"Die-cut flood-fill seed ({seed_xy[0]}, {seed_xy[1]}) landed on barrier.")

    visited = np.zeros((sh, sw), dtype=bool)
    q: deque[Tuple[int, int]] = deque([(sy, sx)])
    visited[sy, sx] = True
    while q:
        cy, cx = q.popleft()
        if cy > 0 and not visited[cy - 1, cx] and not sub[cy - 1, cx]:
            visited[cy - 1, cx] = True
            q.append((cy - 1, cx))
        if cy + 1 < sh and not visited[cy + 1, cx] and not sub[cy + 1, cx]:
            visited[cy + 1, cx] = True
            q.append((cy + 1, cx))
        if cx > 0 and not visited[cy, cx - 1] and not sub[cy, cx - 1]:
            visited[cy, cx - 1] = True
            q.append((cy, cx - 1))
        if cx + 1 < sw and not visited[cy, cx + 1] and not sub[cy, cx + 1]:
            visited[cy, cx + 1] = True
            q.append((cy, cx + 1))

    if visited[0, :].any() or visited[-1, :].any() or visited[:, 0].any() or visited[:, -1].any():
        raise RuntimeError(f"Die-cut flood-fill leaked to canvas edge in band y={y0}..{y1}.")

    full_mask = np.zeros(barrier.shape, dtype=np.uint8)
    full_mask[y0:y1] = visited.astype(np.uint8) * 255
    return full_mask


def extract_diecut_interior_masks(
    source_arr: np.ndarray,
    die_cut_boxes: List[List[int]],
    out_dir: Path,
    corner_radius: int = 16,
) -> Dict[str, Any]:
    """Extract pixel-accurate interior masks strictly inside die-cut strokes (fallback to rounded boxes).

    Writes per-region L-mode PNG masks (front_diecut_mask.png / back_diecut_mask.png for 2 stacked
    sides, or region_01_diecut_mask.png...) plus `combined_diecut_mask.png` for full-canvas audits.
    """
    h, w = source_arr.shape[:2]
    barrier = _detect_violet_barrier(source_arr)
    out_dir.mkdir(parents=True, exist_ok=True)

    boxes = sorted(die_cut_boxes, key=lambda b: (b[1], b[0])) if die_cut_boxes else []
    if not boxes:
        # Auto-infer 1 or 2 vertical halves if barrier exists in top/bottom halves
        half = h // 2
        if barrier[:half].sum() > 200 and barrier[half:].sum() > 200:
            boxes = [[0, 0, w, half], [0, half, w, h]]
        else:
            boxes = [[0, 0, w, h]]

    is_two_sided_vertical = (
        len(boxes) == 2
        and abs(boxes[0][0] - boxes[1][0]) < max(30, w * 0.1)
        and boxes[0][3] <= boxes[1][1] + 20
    )

    combined = np.zeros((h, w), dtype=np.uint8)
    saved_entries: List[Dict[str, Any]] = []

    for idx, (x0, y0, x1, y1) in enumerate(boxes):
        pad_y0 = max(0, y0 - 8)
        pad_y1 = min(h, y1 + 8)
        seed_xy = ((x0 + x1) // 2, (y0 + y1) // 2)
        method = "flood_fill"
        try:
            mask = _flood_fill_interior(barrier, pad_y0, pad_y1, seed_xy)
        except RuntimeError:
            # Safe fallback to supersampled rounded rectangle inside the die-cut box
            method = "rounded_box_fallback"
            cw, ch = max(1, x1 - x0), max(1, y1 - y0)
            ss = 4
            rad = max(0, min(corner_radius, min(cw, ch) // 2))
            box_im = Image.new("L", (cw * ss, ch * ss), 0)
            ImageDraw.Draw(box_im).rounded_rectangle(
                (0, 0, cw * ss - 1, ch * ss - 1), radius=rad * ss, fill=255
            )
            box_arr = np.array(box_im.resize((cw, ch), Image.LANCZOS), dtype=np.uint8)
            mask = np.zeros((h, w), dtype=np.uint8)
            mask[y0:y1, x0:x1] = np.where(box_arr >= 128, 255, 0).astype(np.uint8)

        combined = np.maximum(combined, mask)
        ys, xs = np.where(mask > 0)
        bbox = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1] if xs.size else [0, 0, 0, 0]

        if is_two_sided_vertical:
            fname = "front_diecut_mask.png" if idx == 0 else "back_diecut_mask.png"
        else:
            fname = f"region_{idx + 1:02d}_diecut_mask.png"
        fpath = out_dir / fname
        Image.fromarray(mask, mode="L").save(fpath, "PNG", optimize=True)
        entry = {
            "name": fname,
            "path": str(fpath),
            "method": method,
            "interior_bbox": bbox,
            "interior_pixels": int((mask > 0).sum()),
        }
        saved_entries.append(entry)
        print(f"[DIECUT] Saved {fpath.name} ({method}, bbox={bbox}, px={entry['interior_pixels']})")

    combined_path = out_dir / "combined_diecut_mask.png"
    Image.fromarray(combined, mode="L").save(combined_path, "PNG", optimize=True)
    inside_pct = float((combined > 0).sum()) / float(w * h) * 100.0
    outside_pct = 100.0 - inside_pct
    print(
        f"[DIECUT] Saved {combined_path.name} (inside={inside_pct:.2f}%, outside_transparent={outside_pct:.2f}%)"
    )
    return {
        "combined_path": str(combined_path),
        "combined_mask": combined,
        "regions": saved_entries,
        "inside_pct": round(inside_pct, 2),
        "outside_pct": round(outside_pct, 2),
    }


def generate_material_preview(
    width: int,
    height: int,
    boxes: List[List[int]],
    material_name: str,
    corner_radius: int,
    out_path: Path,
    exact_mask: Optional[np.ndarray] = None,
) -> None:
    """Render blank rounded-rect (or exact die-cut masked) material preview cards on RGBA."""
    preset = MATERIAL_PRESETS[material_name]
    base_rgb = preset["base"]
    hi_rgb = preset["highlight"]
    brushed = preset["brushed"]
    noise_amp = preset["noise"]
    rng = np.random.default_rng(preset["seed"])

    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    for x0, y0, x1, y1 in boxes:
        cw = max(1, x1 - x0)
        ch = max(1, y1 - y0)
        yy, xx = np.mgrid[0:ch, 0:cw].astype(np.float32)
        diag = xx / cw * 0.72 + yy / ch * 0.28
        sheen = np.exp(-((diag - 0.36) ** 2) / 0.11) * 0.65 + np.exp(-((diag - 0.80) ** 2) / 0.16) * 0.28
        if brushed:
            tex_noise = rng.normal(0.0, 1.0, (ch, 1)) * 0.45 + rng.normal(0.0, 0.22, (ch, cw))
        else:
            tex_noise = rng.normal(0.0, 0.45, (ch, cw))
        tex_noise = np.clip(tex_noise, -2.0, 2.0)

        rgb = np.zeros((ch, cw, 3), dtype=np.float32)
        for ch_idx in range(3):
            col = base_rgb[ch_idx] + (hi_rgb[ch_idx] - base_rgb[ch_idx]) * sheen + tex_noise * noise_amp
            rgb[:, :, ch_idx] = np.clip(col, 0, 255)
        card = Image.fromarray(rgb.astype(np.uint8), mode="RGB").convert("RGBA")

        if exact_mask is not None:
            sub_m = exact_mask[y0:y1, x0:x1]
            card.putalpha(Image.fromarray(sub_m, mode="L"))
        else:
            # 4x supersampled anti-aliased rounded mask
            ss = 4
            rad = max(0, min(corner_radius, min(cw, ch) // 2))
            mask = Image.new("L", (cw * ss, ch * ss), 0)
            md = ImageDraw.Draw(mask)
            md.rounded_rectangle((0, 0, cw * ss - 1, ch * ss - 1), radius=rad * ss, fill=255)
            mask = mask.resize((cw, ch), Image.LANCZOS)
            card.putalpha(mask)
        canvas.paste(card, (x0, y0), card)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, "PNG")
    print(f"[PREVIEW] Saved {out_path} ({material_name}, {len(boxes)} region(s))")


def detect_two_zone_cut_and_design(info: Dict[str, Any], raw_arr: Optional[np.ndarray]) -> Optional[Dict[str, Any]]:
    """Detect stacked 2-zone templates (top FILE CUT + bottom FILE DESIGN/FILE IN) and compute Y offset."""
    h = int(info.get("height") or 0)
    w = int(info.get("width") or 0)
    if h <= 0 or w <= 0:
        return None
    layers = info.get("layers") or []
    cut_lyrs = [l for l in layers if re.search(r"file\s*cut|layer\s*cut|cut\s*line", str(l.get("name") or ""), re.IGNORECASE)]
    des_lyrs = [l for l in layers if re.search(r"file\s*design|file\s*in", str(l.get("name") or ""), re.IGNORECASE)]
    if cut_lyrs and des_lyrs:
        cb = cut_lyrs[0].get("bbox") or [0, 0, 0, 0]
        db = des_lyrs[0].get("bbox") or [0, 0, 0, 0]
        if cb[3] > cb[1] and db[3] > db[1] and db[1] >= cb[3] - 10:
            return {
                "layout_type": "two_zone_cut_and_design",
                "cut_bbox": list(cb),
                "design_bbox": list(db),
                "design_offset_y": int(db[1] - cb[1]),
                "zone_height": int(h // 2),
                "source": "layers",
            }
    # Fallback pixel detection: dark opaque silhouette in top half + empty middle seam
    if raw_arr is not None and raw_arr.shape[2] >= 4 and h >= w * 1.6:
        mid = h // 2
        alpha = raw_arr[:, :, 3]
        top_mask = alpha[:mid, :] > 128
        bot_mask = alpha[mid:, :] > 128
        top_ys = np.where(top_mask.any(axis=1))[0]
        bot_ys = np.where(bot_mask.any(axis=1))[0]
        seam_band = alpha[max(0, mid - 12) : min(h, mid + 12), :]
        if top_ys.size >= 20 and int((seam_band > 20).sum()) == 0:
            offset_y = mid
            if bot_ys.size >= 20:
                offset_y = int((mid + bot_ys.min()) - top_ys.min())
            return {
                "layout_type": "two_zone_cut_and_design",
                "cut_top_y": int(top_ys.min()),
                "cut_bottom_y": int(top_ys.max()) + 1,
                "design_offset_y": int(offset_y),
                "zone_height": int(mid),
                "source": "alpha_halves",
            }
    return None


def audit_eyelet_geometry(
    source_arr: np.ndarray,
    dpi: float,
    top_limit_y: Optional[int] = None,
) -> Optional[Dict[str, Any]]:
    """Measure circular eyelet hole diameter and minimum surrounding wall thickness from a FILE CUT alpha mask."""
    if source_arr is None or source_arr.ndim != 3 or source_arr.shape[2] < 4 or dpi <= 0:
        return None
    h, w, _ = source_arr.shape
    y_end = min(h, top_limit_y) if top_limit_y else h
    sub_a = source_arr[:y_end, :, 3] > 128
    if int(sub_a.sum()) < 200:
        return None
    # Locate dark/solid cut silhouette pixels in the upper 35% of the silhouette
    ys, xs = np.where(sub_a)
    sil_top = int(ys.min())
    sil_bot = int(ys.max())
    sil_h = max(1, sil_bot - sil_top + 1)
    scan_bot = min(y_end, sil_top + max(40, int(round(sil_h * 0.35))))

    # Flood-fill exterior transparent region within [0:scan_bot+20] to find enclosed interior holes
    roi_end = min(y_end, scan_bot + 20)
    solid = sub_a[:roi_end, :]
    rh, rw = solid.shape
    exterior = np.zeros((rh, rw), dtype=bool)
    q: deque[Tuple[int, int]] = deque()
    for cx in range(rw):
        if not solid[0, cx]:
            exterior[0, cx] = True
            q.append((0, cx))
    for cy in range(rh):
        for cx in (0, rw - 1):
            if not solid[cy, cx] and not exterior[cy, cx]:
                exterior[cy, cx] = True
                q.append((cy, cx))
    while q:
        cy, cx = q.popleft()
        if cy > 0 and not exterior[cy - 1, cx] and not solid[cy - 1, cx]:
            exterior[cy - 1, cx] = True
            q.append((cy - 1, cx))
        if cy + 1 < rh and not exterior[cy + 1, cx] and not solid[cy + 1, cx]:
            exterior[cy + 1, cx] = True
            q.append((cy + 1, cx))
        if cx > 0 and not exterior[cy, cx - 1] and not solid[cy, cx - 1]:
            exterior[cy, cx - 1] = True
            q.append((cy, cx - 1))
        if cx + 1 < rw and not exterior[cy, cx + 1] and not solid[cy, cx + 1]:
            exterior[cy, cx + 1] = True
            q.append((cy, cx + 1))

    holes = (~solid) & (~exterior)
    hy, hx = np.where(holes)
    if hy.size < 16:
        return None
    # Restrict to the top-most hole component around min hy
    hole_top_y = int(hy.min())
    visited_h = np.zeros((rh, rw), dtype=bool)
    seed_idx = int(np.argmin(hy))
    sy, sx = int(hy[seed_idx]), int(hx[seed_idx])
    hq: deque[Tuple[int, int]] = deque([(sy, sx)])
    visited_h[sy, sx] = True
    comp_pts: List[Tuple[int, int]] = []
    while hq:
        cy, cx = hq.popleft()
        comp_pts.append((cx, cy))
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < rh and 0 <= nx < rw and holes[ny, nx] and not visited_h[ny, nx]:
                visited_h[ny, nx] = True
                hq.append((ny, nx))
    if len(comp_pts) < 16:
        return None
    pts_arr = np.array(comp_pts, dtype=np.int32)
    hx0, hy0 = int(pts_arr[:, 0].min()), int(pts_arr[:, 1].min())
    hx1, hy1 = int(pts_arr[:, 0].max()) + 1, int(pts_arr[:, 1].max()) + 1
    hole_w = hx1 - hx0
    hole_h = hy1 - hy0
    hole_diam_px = 0.5 * (hole_w + hole_h)
    hole_cx = int(round((hx0 + hx1 - 1) / 2.0))
    hole_cy = int(round((hy0 + hy1 - 1) / 2.0))

    # Measure minimum wall thickness along top, left, and right rays from hole edge
    top_wall = 0
    for yy in range(hy0 - 1, -1, -1):
        if solid[yy, hole_cx]:
            top_wall += 1
        else:
            break
    left_wall = 0
    for xx in range(hx0 - 1, -1, -1):
        if solid[hole_cy, xx]:
            left_wall += 1
        else:
            break
    right_wall = 0
    for xx in range(hx1, rw):
        if solid[hole_cy, xx]:
            right_wall += 1
        else:
            break
    min_wall_px = min(top_wall, left_wall, right_wall)
    hole_in = hole_diam_px / dpi
    wall_in = min_wall_px / dpi
    status = "PASS" if (hole_in >= 0.09 and wall_in >= 0.12) else "WARN"
    return {
        "status": status,
        "hole_bbox": [hx0, hy0, hx1, hy1],
        "hole_center": [hole_cx, hole_cy],
        "hole_diameter_px": round(hole_diam_px, 2),
        "hole_diameter_in": round(hole_in, 4),
        "wall_top_px": top_wall,
        "wall_left_px": left_wall,
        "wall_right_px": right_wall,
        "min_wall_px": min_wall_px,
        "min_wall_in": round(wall_in, 4),
        "target_note": "hole >= 0.09 in, wall >= 0.12 in (ideal 0.13-0.15 in)",
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Read-only inspector for vendor .tif/.tiff (Tag 37724), .psd, or guides .png print templates."
    )
    parser.add_argument("--input", required=True, help="Path to vendor template (.tif, .tiff, .psd, or guides .png).")
    parser.add_argument("--json-out", help="Optional output path for structured JSON inspection report.")
    parser.add_argument("--guides-out", help="Optional output path for transparent RGBA guides_overlay.png.")
    parser.add_argument(
        "--diecut-masks-out",
        help="Optional output directory for pixel-accurate die-cut interior masks (front/back + combined).",
    )
    parser.add_argument(
        "--guide-band-px",
        type=int,
        default=55,
        help="Inner border band width (px) kept around die-cut boxes for guides overlay (0 disables).",
    )
    parser.add_argument(
        "--preview-materials",
        help=f"Comma-separated preview presets ({', '.join(MATERIAL_PRESETS.keys())}).",
    )
    parser.add_argument("--preview-dir", help="Output directory for generated material preview PNGs.")
    parser.add_argument(
        "--die-cut-boxes",
        type=parse_boxes_override,
        help="Manual override 'x0,y0,x1,y1;x0,y0,x1,y1' for die-cut regions.",
    )
    parser.add_argument("--corner-radius", type=int, default=16, help="Corner radius px for blank previews (default: 16).")
    parser.add_argument(
        "--audit-eyelet",
        action="store_true",
        help="Explicitly measure eyelet hole diameter and surrounding wall thickness (in) from alpha cut mask.",
    )
    return parser


def main() -> int:
    configure_utf8_stdio()
    args = build_parser().parse_args()

    in_path = Path(args.input).resolve()
    if not in_path.is_file():
        print(f"Template file not found: {in_path}", file=sys.stderr)
        return 1

    ext = in_path.suffix.lower()
    raw_source_arr: Optional[np.ndarray] = None
    rgb_arr: Optional[np.ndarray] = None

    if ext in (".tif", ".tiff"):
        info = inspect_tiff(in_path)
        try:
            with Image.open(in_path) as cim:
                rgb_arr = np.array(cim.convert("RGB"))
                raw_source_arr = rgb_arr
        except Exception:
            rgb_arr = None
    elif ext == ".psd":
        info = inspect_psd(in_path)
        if args.guides_out or args.diecut_masks_out:
            try:
                from psd_tools import PSDImage  # type: ignore

                comp = PSDImage.open(str(in_path)).composite()
                if comp is not None:
                    rgb_arr = np.array(comp.convert("RGB"))
                    raw_source_arr = rgb_arr
            except Exception:
                rgb_arr = None
    elif ext == ".png":
        with Image.open(in_path) as pim:
            w, h = pim.size
            dpi = pim.info.get("dpi", (300, 300))
            raw_source_arr = np.array(pim.convert("RGBA"))
            rgb_arr = raw_source_arr[:, :, :3]
            info = {
                "file": str(in_path),
                "format": "PNG_GUIDES",
                "width": w,
                "height": h,
                "dpi_x": round(float(dpi[0]), 2) if dpi else 300.0,
                "dpi_y": round(float(dpi[1]), 2) if dpi else 300.0,
                "color_mode": pim.mode,
                "bit_depth": 8,
                "layers": [],
            }
    else:
        print(f"Unsupported template extension '{ext}' (expected .tif, .tiff, .psd, or .png).", file=sys.stderr)
        return 2

    regions = detect_regions(info, rgb_arr)
    info["detected_regions"] = regions

    two_zone = detect_two_zone_cut_and_design(info, raw_source_arr)
    if two_zone is not None:
        info["two_zone_layout"] = two_zone
        info["layout_type"] = two_zone["layout_type"]
        info["design_offset_y"] = two_zone["design_offset_y"]

    if args.audit_eyelet or two_zone is not None:
        top_lim = int(two_zone["zone_height"]) if two_zone is not None else None
        eyelet = audit_eyelet_geometry(raw_source_arr, float(info.get("dpi_x") or 300.0), top_limit_y=top_lim)
        if eyelet is not None:
            info["eyelet_audit"] = eyelet

    if args.die_cut_boxes:
        die_cut_boxes = args.die_cut_boxes
    else:
        die_cut_boxes = [d["bbox"] for d in regions["die_cut_candidates"]]

    print(
        f"[TEMPLATE] {in_path.name} | {info['format']} | "
        f"{info['width']}x{info['height']} px @ {info['dpi_x']}x{info['dpi_y']} DPI | "
        f"Mode: {info['color_mode']} {info['bit_depth']}-bit | Layers: {len(info['layers'])}"
    )
    print(f"  Dividers ({len(regions['divider_lines'])}): {[d['bbox'] for d in regions['divider_lines']]}")
    print(f"  Die-cut boxes ({len(die_cut_boxes)}): {die_cut_boxes}")
    print(f"  Safe-zone boxes ({len(regions['safe_zone_candidates'])}): {[s['bbox'] for s in regions['safe_zone_candidates']]}")
    print(f"  Side labels ({len(regions['side_labels'])}): {[s['name'] for s in regions['side_labels']]}")
    if info.get("two_zone_layout"):
        tz = info["two_zone_layout"]
        print(f"  Two-zone layout: {tz['layout_type']} | design_offset_y={tz['design_offset_y']}px ({tz['source']})")
    if info.get("eyelet_audit"):
        ea = info["eyelet_audit"]
        print(
            f"  Eyelet audit [{ea['status']}]: hole={ea['hole_diameter_in']} in ({ea['hole_diameter_px']}px) | "
            f"min_wall={ea['min_wall_in']} in ({ea['min_wall_px']}px) [{ea['target_note']}]"
        )

    if args.guides_out:
        if rgb_arr is None:
            print("[GUIDES] ERROR: Could not load composite RGB image for guide extraction.", file=sys.stderr)
            return 1
        extract_guides_overlay(
            rgb_arr=rgb_arr,
            info=info,
            regions=regions,
            die_cut_boxes=die_cut_boxes,
            out_path=Path(args.guides_out).resolve(),
            guide_band_px=args.guide_band_px,
        )

    exact_combined_mask: Optional[np.ndarray] = None
    extracted_region_boxes: List[List[int]] = []
    if args.diecut_masks_out:
        if raw_source_arr is None:
            print("[DIECUT] ERROR: Could not load source pixels for die-cut interior mask extraction.", file=sys.stderr)
            return 1
        dc_res = extract_diecut_interior_masks(
            source_arr=raw_source_arr,
            die_cut_boxes=die_cut_boxes,
            out_dir=Path(args.diecut_masks_out).resolve(),
            corner_radius=args.corner_radius,
        )
        exact_combined_mask = dc_res["combined_mask"]
        extracted_region_boxes = [
            r["interior_bbox"] for r in dc_res["regions"] if r["interior_bbox"][2] > r["interior_bbox"][0]
        ]
        info["diecut_interior_masks"] = {
            "combined_path": dc_res["combined_path"],
            "inside_pct": dc_res["inside_pct"],
            "outside_pct": dc_res["outside_pct"],
            "regions": dc_res["regions"],
        }

    if args.json_out:
        jp = Path(args.json_out).resolve()
        jp.parent.mkdir(parents=True, exist_ok=True)
        jp.write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[JSON] Saved {jp}")

    if args.preview_materials:
        if not args.preview_dir:
            print("--preview-materials requires --preview-dir.", file=sys.stderr)
            return 2
        materials = [m.strip().lower() for m in args.preview_materials.split(",") if m.strip()]
        unknown = [m for m in materials if m not in MATERIAL_PRESETS]
        if unknown:
            print(f"Unknown material preset(s): {unknown}. Supported: {list(MATERIAL_PRESETS.keys())}", file=sys.stderr)
            return 2
        preview_boxes = (
            die_cut_boxes
            if die_cut_boxes
            else (extracted_region_boxes if extracted_region_boxes else [[8, 8, info["width"] - 8, info["height"] - 8]])
        )
        pdir = Path(args.preview_dir).resolve()
        for mat in materials:
            generate_material_preview(
                width=info["width"],
                height=info["height"],
                boxes=preview_boxes,
                material_name=mat,
                corner_radius=args.corner_radius,
                out_path=pdir / f"preview_{mat}.png",
                exact_mask=exact_combined_mask,
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
