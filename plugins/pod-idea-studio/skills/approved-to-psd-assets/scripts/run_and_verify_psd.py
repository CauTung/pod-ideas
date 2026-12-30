"""Run an Adobe Photoshop ExtendScript (.jsx) silently via COM and verify outputs.

Combines the repetitive GĐ 2 build-and-audit loop into one CLI command:
  1. Optionally normalize .jsx line endings LF -> CRLF (UTF-8 without BOM).
  2. Write `._silent_run.tmp` (and optional `._output_override.tmp`) beside the .jsx.
  3. Dispatch `Photoshop.Application.DoJavaScriptFile()` via pywin32 COM.
  4. Read and check `build_psd.log` (or newest .log) for ERROR lines.
  5. Inspect generated .psd file(s) with `psd-tools` (size, DPI, mode, layer tree,
     live TypeLayers, clipping masks, required/forbidden visibility assertions).
  6. Audit transparent PNG exports for true `alpha == 0` background transparency.
  7. Optionally invoke sibling `validate_with_photoshop_agent.py --psd-dir`.
"""

import argparse
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def configure_utf8_stdio() -> None:
    """Reconfigure stdout/stderr to UTF-8 so Vietnamese layer names print safely."""
    for stream in (sys.stdout, sys.stderr):
        reconf = getattr(stream, "reconfigure", None)
        if callable(reconf):
            try:
                reconf(encoding="utf-8", errors="replace")
            except Exception:
                pass


def parse_size(spec: str) -> Tuple[int, int]:
    """Parse 'WxH' string into (width, height) integers."""
    parts = spec.lower().split("x")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError(f"Invalid size '{spec}', expected 'WxH'")
    try:
        w, h = int(parts[0].strip()), int(parts[1].strip())
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"Invalid size '{spec}', expected integer 'WxH'") from exc
    if w <= 0 or h <= 0:
        raise argparse.ArgumentTypeError(f"Size must be positive: '{spec}'")
    return w, h


def ensure_crlf_utf8(jsx_path: Path) -> bool:
    """Convert bare LF line endings to CRLF (preserving UTF-8 without BOM).

    Returns True if the file was modified.
    """
    raw = jsx_path.read_bytes()
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw[3:].decode("utf-8") if has_bom else raw.decode("utf-8")
    normalized = re.sub(r"(?<!\r)\n", "\r\n", text)
    if normalized != text or has_bom:
        jsx_path.write_bytes(normalized.encode("utf-8"))
        return True
    return False


def write_utf8_nobom(path: Path, text: str) -> None:
    """Write text to path as UTF-8 without BOM."""
    path.write_bytes(text.encode("utf-8"))


def find_build_log(
    explicit_log: Optional[str],
    output_dir: Optional[Path],
    jsx_path: Optional[Path],
    start_ts: float,
) -> Optional[Path]:
    """Locate build_psd.log or the newest *.log updated after start_ts."""
    if explicit_log:
        p = Path(explicit_log)
        return p if p.is_file() else None

    search_dirs: List[Path] = []
    if output_dir and output_dir.is_dir():
        search_dirs.append(output_dir)
    if jsx_path:
        parent = jsx_path.parent
        for cand in (parent / "04_psd_output", parent.parent / "04_psd_output", parent):
            if cand.is_dir() and cand not in search_dirs:
                search_dirs.append(cand)

    for d in search_dirs:
        standard = d / "build_psd.log"
        if standard.is_file():
            return standard

    newest: Optional[Path] = None
    newest_mtime = start_ts - 2.0
    for d in search_dirs:
        for lp in d.glob("*.log"):
            try:
                mt = lp.stat().st_mtime
            except OSError:
                continue
            if mt >= newest_mtime:
                newest_mtime = mt
                newest = lp
    return newest


def run_jsx_via_com(
    jsx_path: Path,
    output_dir: Optional[Path],
    normalize_crlf: bool,
    explicit_log: Optional[str],
) -> Dict[str, Any]:
    """Execute a .jsx script via Photoshop COM and collect log status."""
    result: Dict[str, Any] = {
        "jsx": str(jsx_path),
        "crlf_normalized": False,
        "elapsed_sec": 0.0,
        "log_path": None,
        "log_lines": [],
        "log_errors": [],
        "com_error": None,
        "ok": True,
    }

    if not jsx_path.is_file():
        result["ok"] = False
        result["com_error"] = f"JSX file not found: {jsx_path}"
        return result

    if normalize_crlf:
        try:
            result["crlf_normalized"] = ensure_crlf_utf8(jsx_path)
        except Exception as exc:
            result["ok"] = False
            result["com_error"] = f"Failed to normalize CRLF on JSX: {exc}"
            return result

    script_dir = jsx_path.parent
    silent_flag = script_dir / "._silent_run.tmp"
    override_flag = script_dir / "._output_override.tmp"
    start_ts = time.time()

    try:
        write_utf8_nobom(silent_flag, "1")
        if output_dir is not None:
            output_dir.mkdir(parents=True, exist_ok=True)
            write_utf8_nobom(override_flag, str(output_dir.resolve()))
        elif override_flag.exists():
            override_flag.unlink()

        import win32com.client  # type: ignore

        print(f"[COM] Launching Photoshop DoJavaScriptFile: {jsx_path}")
        ps_app = win32com.client.Dispatch("Photoshop.Application")
        ps_app.DoJavaScriptFile(str(jsx_path.resolve()))
        result["elapsed_sec"] = round(time.time() - start_ts, 2)
        print(f"[COM] Finished in {result['elapsed_sec']:.2f}s")
    except Exception as exc:
        result["elapsed_sec"] = round(time.time() - start_ts, 2)
        result["ok"] = False
        result["com_error"] = str(exc)
        print(f"[COM] ERROR after {result['elapsed_sec']:.2f}s: {exc}")
    finally:
        for flag in (silent_flag, override_flag):
            if flag.exists():
                try:
                    flag.unlink()
                except OSError:
                    pass

    log_path = find_build_log(explicit_log, output_dir, jsx_path, start_ts)
    if log_path is not None:
        result["log_path"] = str(log_path)
        try:
            raw_log = log_path.read_text(encoding="utf-8", errors="replace").lstrip("\ufeff")
            lines = [ln.rstrip("\r") for ln in raw_log.splitlines()]
        except Exception as exc:
            lines = [f"ERROR: Could not read log {log_path}: {exc}"]
        result["log_lines"] = lines
        print(f"[LOG] {log_path}:")
        for ln in lines:
            print(f"  {ln}")
            if re.match(r"^\s*ERROR\s*:", ln, re.IGNORECASE):
                result["log_errors"].append(ln)
        if result["log_errors"]:
            result["ok"] = False
    else:
        print("[LOG] (no build log found)")

    return result


def extract_psd_dpi(psd: Any) -> Tuple[Optional[float], Optional[float]]:
    """Read horizontal/vertical DPI from PSD image resource 1005 (ResolutionInfo)."""
    try:
        res_info = psd.image_resources.get_data(1005)
    except Exception:
        res_info = None
    if res_info is None:
        try:
            resources = getattr(psd, "image_resources", {})
            entry = resources.get(1005) if hasattr(resources, "get") else None
            res_info = getattr(entry, "data", entry) if entry is not None else None
        except Exception:
            res_info = None
    if res_info is None:
        return None, None

    h_raw = getattr(res_info, "horizontal", None)
    v_raw = getattr(res_info, "vertical", None)
    if h_raw is None:
        return None, None

    def _to_dpi(val: Any) -> Optional[float]:
        if val is None:
            return None
        num = float(val)
        # PSD ResolutionInfo stores fixed-point 16.16 (e.g. 300 * 65536 = 19660800)
        if num > 10000:
            return round(num / 65536.0, 2)
        return round(num, 2)

    h_dpi = _to_dpi(h_raw)
    v_dpi = _to_dpi(v_raw if v_raw is not None else h_raw)
    return h_dpi, v_dpi


def classify_layer_kind(layer: Any) -> str:
    """Return a concise readable tag for a psd-tools layer object."""
    kind = str(getattr(layer, "kind", "") or "").lower()
    if getattr(layer, "is_group", lambda: False)() or kind == "group":
        return "Group"
    if kind == "type":
        return "Type"
    if kind == "shape":
        return "Shape"
    if kind == "smartobject":
        return "SmartObj"
    if kind in {
        "pixel",
        "background",
    }:
        return "Pixel"
    if kind in {
        "brightnesscontrast",
        "levels",
        "curves",
        "exposure",
        "vibrance",
        "huesaturation",
        "colorbalance",
        "blackandwhite",
        "photofilter",
        "channelmixer",
        "colorlookup",
        "invert",
        "posterize",
        "threshold",
        "gradientmap",
        "selectivecolor",
        "solidcolorfill",
        "gradientfill",
        "patternfill",
    }:
        return "Adjust"
    return kind.capitalize() if kind else "Layer"


def format_text_preview(text: str, max_len: int = 60) -> str:
    """Escape line breaks and truncate text previews for single-line tree display."""
    cleaned = text.replace("\r\n", "\\n").replace("\r", "\\n").replace("\n", "\\n")
    if len(cleaned) > max_len:
        cleaned = cleaned[: max_len - 3] + "..."
    return cleaned


def walk_psd_layers(container: Any, depth: int, stats: Dict[str, Any], tree_lines: List[str], flat: List[Dict[str, Any]]) -> None:
    """Recursively collect layer statistics and formatted tree lines (top-to-bottom)."""
    try:
        children = list(container)
    except Exception:
        return

    # Iterate top-most visual layer first (reverse psd-tools bottom-to-top list)
    for layer in reversed(children):
        name = str(getattr(layer, "name", "") or "")
        tag = classify_layer_kind(layer)
        visible = bool(getattr(layer, "visible", True))
        clipping = bool(getattr(layer, "clipping", False))
        bbox = getattr(layer, "bbox", (0, 0, 0, 0))
        b_str = f"({bbox[0]},{bbox[1]})-({bbox[2]},{bbox[3]})"

        stats["total_layers"] += 1
        if tag == "Group":
            stats["groups"] += 1
        elif tag == "Type":
            stats["text_layers"] += 1
        elif tag == "Adjust":
            stats["adjustment_layers"] += 1
        if clipping:
            stats["clipping_layers"] += 1

        text_preview = ""
        if tag == "Type":
            raw_text = str(getattr(layer, "text", "") or "")
            text_preview = format_text_preview(raw_text)

        flat.append({
            "name": name,
            "kind": tag,
            "visible": visible,
            "clipping": clipping,
            "bbox": [int(x) for x in bbox],
            "depth": depth,
            "text": text_preview if tag == "Type" else None,
        })

        indent = "  " * depth
        vis_str = "ON" if visible else "OFF"
        clip_str = " [CLIP]" if clipping else ""
        extra = f' "{text_preview}"' if tag == "Type" else ""
        tree_lines.append(f"{indent}- [{tag}] {name} ({vis_str}){clip_str} {b_str}{extra}")

        if tag == "Group":
            walk_psd_layers(layer, depth + 1, stats, tree_lines, flat)


def match_layer_name(layer_name: str, query: str) -> bool:
    """Case-insensitive exact or substring match for layer assertions."""
    ln = layer_name.strip().lower()
    q = query.strip().lower()
    return ln == q or q in ln


def verify_psd_file(
    psd_path: Path,
    expect_size: Optional[Tuple[int, int]],
    expect_dpi: Optional[int],
    min_text_layers: int,
    require_layers: List[str],
    forbid_visible: List[str],
) -> Dict[str, Any]:
    """Inspect a single PSD binary and evaluate structural assertions."""
    report: Dict[str, Any] = {
        "path": str(psd_path),
        "exists": psd_path.is_file(),
        "size": None,
        "dpi": None,
        "color_mode": None,
        "depth": None,
        "stats": {
            "total_layers": 0,
            "groups": 0,
            "text_layers": 0,
            "clipping_layers": 0,
            "adjustment_layers": 0,
        },
        "failures": [],
        "ok": True,
    }
    if not psd_path.is_file():
        report["ok"] = False
        report["failures"].append(f"PSD file not found: {psd_path}")
        return report

    from psd_tools import PSDImage  # type: ignore

    psd = PSDImage.open(str(psd_path))
    w, h = int(psd.width), int(psd.height)
    h_dpi, v_dpi = extract_psd_dpi(psd)
    cm_raw = getattr(psd, "color_mode", "UNKNOWN")
    cm_map = {0: "BITMAP", 1: "GRAYSCALE", 2: "INDEXED", 3: "RGB", 4: "CMYK", 7: "MULTICHANNEL", 8: "DUOTONE", 9: "LAB"}
    try:
        color_mode = cm_map.get(int(cm_raw), str(getattr(cm_raw, "name", cm_raw)))
    except Exception:
        color_mode = str(getattr(cm_raw, "name", cm_raw))
    depth = int(getattr(psd, "depth", 0) or 0)

    report["size"] = [w, h]
    report["dpi"] = [h_dpi, v_dpi] if h_dpi is not None else None
    report["color_mode"] = color_mode
    report["depth"] = depth

    tree_lines: List[str] = []
    flat_layers: List[Dict[str, Any]] = []
    walk_psd_layers(psd, 0, report["stats"], tree_lines, flat_layers)

    # Visibility-agnostic structural skeleton (for --check-same-structure across multi-edition PSDs)
    skeleton = [
        f"{item['depth']}|{item['kind']}|{int(item['clipping'])}|{item['name']}"
        for item in flat_layers
    ]
    report["structure_sig"] = hashlib.sha256("\n".join(skeleton).encode("utf-8")).hexdigest()[:16]
    report["_skeleton"] = skeleton

    dpi_disp = f"{h_dpi:g}" if h_dpi is not None else "unknown"
    size_mb = psd_path.stat().st_size / (1024 * 1024)
    st = report["stats"]
    print(f"\n[PSD] {psd_path.name} ({size_mb:.2f} MB)")
    print(
        f"  Canvas: {w}x{h} px @ {dpi_disp} DPI | Mode: {color_mode} {depth}-bit | "
        f"Layers: {st['total_layers']} (Groups={st['groups']}, Type={st['text_layers']}, "
        f"Clip={st['clipping_layers']}, Adjust={st['adjustment_layers']})"
    )
    print("  Layer Tree:")
    for line in tree_lines:
        print(f"    {line}")

    if expect_size is not None and (w, h) != expect_size:
        report["failures"].append(f"Canvas size {w}x{h} != expected {expect_size[0]}x{expect_size[1]}")

    if expect_dpi is not None:
        if h_dpi is None:
            report["failures"].append(f"DPI could not be read (expected {expect_dpi})")
        elif abs(h_dpi - expect_dpi) > 0.5:
            report["failures"].append(f"DPI {h_dpi:g} != expected {expect_dpi}")

    if st["text_layers"] < min_text_layers:
        report["failures"].append(f"Live TypeLayers count {st['text_layers']} < min required {min_text_layers}")

    for req in require_layers:
        if not any(match_layer_name(item["name"], req) for item in flat_layers):
            report["failures"].append(f"Missing required layer/group matching '{req}'")

    for forb in forbid_visible:
        vis_hits = [item["name"] for item in flat_layers if match_layer_name(item["name"], forb) and item["visible"]]
        if vis_hits:
            report["failures"].append(f"Forbidden visible layer(s) matching '{forb}': {vis_hits}")

    report["ok"] = len(report["failures"]) == 0
    status = "PASS" if report["ok"] else "FAIL"
    print(f"  Result: {status}")
    for fail in report["failures"]:
        print(f"    - FAIL: {fail}")
    return report


def verify_transparent_png(
    png_path: Path,
    min_transparent_pct: float,
    diecut_mask_path: Optional[Path] = None,
    max_outside_pixels: int = 0,
) -> Dict[str, Any]:
    """Audit a PNG export for true alpha==0 transparency and optional 0px die-cut overflow."""
    report: Dict[str, Any] = {
        "path": str(png_path),
        "exists": png_path.is_file(),
        "size": None,
        "mode": None,
        "has_alpha": False,
        "transparent_pct": 0.0,
        "opaque_pct": 0.0,
        "content_bbox": None,
        "diecut_outside_pixels": None,
        "diecut_outside_bbox": None,
        "failures": [],
        "ok": True,
    }
    if not png_path.is_file():
        report["ok"] = False
        report["failures"].append(f"PNG file not found: {png_path}")
        return report

    import numpy as np
    from PIL import Image

    with Image.open(png_path) as im:
        report["mode"] = im.mode
        report["size"] = [im.width, im.height]
        if im.mode not in ("RGBA", "LA", "PA"):
            report["ok"] = False
            report["failures"].append(f"PNG mode '{im.mode}' has no alpha channel")
            print(f"\n[PNG] {png_path.name}: FAIL (mode={im.mode}, no alpha)")
            return report

        alpha = np.array(im.convert("RGBA"))[:, :, 3]
        total = int(alpha.size)
        zero_cnt = int((alpha == 0).sum())
        nonzero_mask = alpha > 0
        nz_cnt = int(nonzero_mask.sum())
        trans_pct = (zero_cnt / total * 100.0) if total > 0 else 0.0
        opaque_pct = (nz_cnt / total * 100.0) if total > 0 else 0.0

        report["has_alpha"] = True
        report["transparent_pct"] = round(trans_pct, 2)
        report["opaque_pct"] = round(opaque_pct, 2)

        if nz_cnt > 0:
            ys, xs = np.where(nonzero_mask)
            report["content_bbox"] = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]

        if trans_pct < min_transparent_pct:
            report["failures"].append(
                f"Transparent pixels {trans_pct:.2f}% < min required {min_transparent_pct:.2f}%"
            )

        if diecut_mask_path is not None:
            if not diecut_mask_path.is_file():
                report["failures"].append(f"Die-cut mask not found: {diecut_mask_path}")
            else:
                with Image.open(diecut_mask_path) as mim:
                    if mim.size != im.size:
                        report["failures"].append(
                            f"Die-cut mask size {mim.width}x{mim.height} != PNG size {im.width}x{im.height}"
                        )
                    else:
                        if mim.mode in ("RGBA", "LA"):
                            m_arr = np.array(mim.convert("RGBA"))[:, :, 3] > 0
                        else:
                            m_arr = np.array(mim.convert("L")) > 0
                        outside_mask = nonzero_mask & (~m_arr)
                        out_cnt = int(outside_mask.sum())
                        report["diecut_outside_pixels"] = out_cnt
                        if out_cnt > 0:
                            oys, oxs = np.where(outside_mask)
                            report["diecut_outside_bbox"] = [
                                int(oxs.min()), int(oys.min()), int(oxs.max()) + 1, int(oys.max()) + 1
                            ]
                        if out_cnt > max_outside_pixels:
                            report["failures"].append(
                                f"Die-cut overflow: {out_cnt} opaque pixel(s) outside mask "
                                f"(max allowed={max_outside_pixels}, bbox={report['diecut_outside_bbox']})"
                            )

        report["ok"] = len(report["failures"]) == 0
        status = "PASS" if report["ok"] else "FAIL"
        dc_note = (
            f" | outside_diecut: {report['diecut_outside_pixels']} px"
            if report["diecut_outside_pixels"] is not None
            else ""
        )
        print(
            f"\n[PNG] {png_path.name} ({im.width}x{im.height}, {im.mode}): {status} | "
            f"alpha==0: {trans_pct:.2f}% | alpha>0: {opaque_pct:.2f}% | bbox: {report['content_bbox']}{dc_note}"
        )
        for fail in report["failures"]:
            print(f"    - FAIL: {fail}")
    return report


def _normalize_skel_entry(entry: str, ignore_parens: bool) -> str:
    if not ignore_parens:
        return entry
    parts = entry.split("|", 3)
    if len(parts) == 4:
        parts[3] = re.sub(r"\s*\([^)]*\)\s*$", "", parts[3]).strip()
        return "|".join(parts)
    return entry


def check_same_psd_structure(psd_checks: List[Dict[str, Any]], ignore_parens: bool = False) -> Dict[str, Any]:
    """Verify all inspected PSDs share the exact same layer hierarchy (visibility-agnostic)."""
    valid = [c for c in psd_checks if c.get("exists") and "_skeleton" in c]
    res: Dict[str, Any] = {
        "checked": len(valid),
        "ignore_parens": ignore_parens,
        "reference": None,
        "reference_sig": None,
        "mismatches": [],
        "ok": True,
    }
    if len(valid) < 2:
        return res

    ref = valid[0]
    ref_name = Path(ref["path"]).name
    ref_skel = [_normalize_skel_entry(e, ignore_parens) for e in ref["_skeleton"]]
    ref_sig = hashlib.sha256("\n".join(ref_skel).encode("utf-8")).hexdigest()[:16]
    res["reference"] = ref_name
    res["reference_sig"] = ref_sig

    for item in valid[1:]:
        cur_name = Path(item["path"]).name
        cur_skel = [_normalize_skel_entry(e, ignore_parens) for e in item["_skeleton"]]
        cur_sig = hashlib.sha256("\n".join(cur_skel).encode("utf-8")).hexdigest()[:16]
        if cur_skel != ref_skel:
            diff_detail = f"count {len(cur_skel)} vs {len(ref_skel)}"
            for i, (a, b) in enumerate(zip(ref_skel, cur_skel)):
                if a != b:
                    diff_detail = f"first diff at index {i}: '{b}' != '{a}'"
                    break
            res["mismatches"].append({
                "file": cur_name,
                "sig": cur_sig,
                "detail": diff_detail,
            })

    res["ok"] = len(res["mismatches"]) == 0
    mode_tag = " (ignoring trailing '(...)' notes)" if ignore_parens else ""
    if res["ok"]:
        print(
            f"\n[STRUCT] PASS — All {len(valid)} PSDs share identical layer structure{mode_tag} "
            f"(sig={ref_sig}, layers={len(ref_skel)})"
        )
    else:
        print(f"\n[STRUCT] FAIL — Structure mismatch vs reference {ref_name} (sig={ref_sig}){mode_tag}:")
        for m in res["mismatches"]:
            print(f"    - {m['file']} (sig={m['sig']}): {m['detail']}")
    return res


def run_photoshop_agent_validator(
    psd_dir: Path,
    archetype: Optional[str],
    order_json: Optional[Path] = None,
) -> Dict[str, Any]:
    """Invoke sibling validate_with_photoshop_agent.py on psd_dir (auto-picking sample_order_test.json if present)."""
    validator = Path(__file__).resolve().parent / "validate_with_photoshop_agent.py"
    if not validator.is_file():
        return {"ok": False, "returncode": 1, "error": f"Validator not found: {validator}"}

    cmd = [sys.executable, str(validator), "--psd-dir", str(psd_dir)]
    if archetype:
        cmd.extend(["--archetype", archetype])
    if order_json and order_json.is_file():
        cmd.extend(["--order-json", str(order_json)])

    print(f"\n[AGENT] Running: {' '.join(cmd)}")
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.stdout:
        print(proc.stdout.rstrip())
    if proc.stderr:
        print(proc.stderr.rstrip(), file=sys.stderr)
    return {"ok": proc.returncode == 0, "returncode": proc.returncode, "order_json": str(order_json) if order_json else None}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run a Photoshop .jsx script silently via COM and verify PSD / PNG outputs."
    )
    parser.add_argument("--jsx", help="Path to ExtendScript .jsx file to execute via Photoshop COM.")
    parser.add_argument("--no-crlf", action="store_true", help="Skip automatic LF -> CRLF normalization.")
    parser.add_argument("--output-dir", help="Optional output folder override written to ._output_override.tmp.")
    parser.add_argument("--log", help="Optional explicit path to build_psd.log.")
    parser.add_argument("--verify-only", action="store_true", help="Skip COM run and only verify existing outputs.")
    parser.add_argument("--psd", action="append", default=[], help="Specific .psd file to verify (repeatable).")
    parser.add_argument("--psd-dir", help="Directory containing *.psd files to verify.")
    parser.add_argument("--expect-size", type=parse_size, help="Expected PSD canvas size WxH (e.g. 4500x5400).")
    parser.add_argument("--expect-dpi", type=int, help="Expected PSD DPI (e.g. 300).")
    parser.add_argument("--min-text-layers", type=int, default=0, help="Minimum live TypeLayers per PSD.")
    parser.add_argument("--require-layer", action="append", default=[], help="Required layer/group name (repeatable).")
    parser.add_argument("--forbid-visible", action="append", default=[], help="Layer/group that must be hidden (repeatable).")
    parser.add_argument("--transparent-png", action="append", default=[], help="PNG export to verify alpha==0 (repeatable).")
    parser.add_argument("--min-transparent-pct", type=float, default=5.0, help="Min %% alpha==0 pixels for PNG PASS.")
    parser.add_argument(
        "--diecut-mask",
        help="Optional L/RGBA mask PNG (white=inside die-cut) to verify 0px artwork overflow outside cut line.",
    )
    parser.add_argument(
        "--max-outside-pixels",
        type=int,
        default=0,
        help="Max allowed opaque pixels outside --diecut-mask (default: 0).",
    )
    parser.add_argument(
        "--check-same-structure",
        action="store_true",
        help="Assert all verified PSDs share identical visibility-agnostic layer tree structure.",
    )
    parser.add_argument(
        "--ignore-parens",
        action="store_true",
        help="With --check-same-structure, ignore trailing '(...)' color/note annotations on layer names.",
    )
    parser.add_argument("--validate-agent", action="store_true", help="Also run validate_with_photoshop_agent.py.")
    parser.add_argument("--archetype", help="Archetype forwarded to validate_with_photoshop_agent.py.")
    parser.add_argument("--order-json", help="Optional sample_order_test.json forwarded to validate_with_photoshop_agent.py.")
    parser.add_argument("--json-report", help="Optional path to save structured JSON report.")
    return parser


def main() -> int:
    configure_utf8_stdio()
    args = build_parser().parse_args()

    overall_failures: List[str] = []
    report: Dict[str, Any] = {
        "com_run": None,
        "psd_checks": [],
        "png_checks": [],
        "agent_validation": None,
        "failures": overall_failures,
        "ok": True,
    }

    jsx_path = Path(args.jsx).resolve() if args.jsx else None
    output_dir = Path(args.output_dir).resolve() if args.output_dir else None

    if args.jsx and not args.verify_only:
        com_res = run_jsx_via_com(jsx_path, output_dir, not args.no_crlf, args.log)
        report["com_run"] = com_res
        if not com_res["ok"]:
            if com_res["com_error"]:
                overall_failures.append(f"COM/JSX error: {com_res['com_error']}")
            for err in com_res["log_errors"]:
                overall_failures.append(f"Log error: {err}")

    # Resolve target PSD list
    psd_targets: List[Path] = []
    for p_raw in args.psd:
        for expanded in sorted(glob.glob(p_raw)) or [p_raw]:
            psd_targets.append(Path(expanded).resolve())

    psd_dir: Optional[Path] = Path(args.psd_dir).resolve() if args.psd_dir else None
    if psd_dir is None and not psd_targets and jsx_path is not None:
        if output_dir is not None and output_dir.is_dir():
            psd_dir = output_dir
        else:
            for cand in (jsx_path.parent / "04_psd_output", jsx_path.parent.parent / "04_psd_output"):
                if cand.is_dir():
                    psd_dir = cand.resolve()
                    break

    if psd_dir is not None:
        if psd_dir.is_dir():
            for p in sorted(psd_dir.glob("*.psd")):
                if p.resolve() not in psd_targets:
                    psd_targets.append(p.resolve())
        else:
            overall_failures.append(f"PSD directory not found: {psd_dir}")

    if not psd_targets and not args.transparent_png and not (args.jsx and not args.verify_only):
        print("No inputs specified. Provide --jsx, --psd, --psd-dir, or --transparent-png.", file=sys.stderr)
        return 2

    for psd_p in psd_targets:
        res = verify_psd_file(
            psd_p,
            expect_size=args.expect_size,
            expect_dpi=args.expect_dpi,
            min_text_layers=args.min_text_layers,
            require_layers=args.require_layer,
            forbid_visible=args.forbid_visible,
        )
        report["psd_checks"].append(res)
        for fail in res["failures"]:
            overall_failures.append(f"{psd_p.name}: {fail}")

    diecut_mask_p = Path(args.diecut_mask).resolve() if args.diecut_mask else None
    for png_raw in args.transparent_png:
        png_p = Path(png_raw).resolve()
        res = verify_transparent_png(
            png_p,
            min_transparent_pct=args.min_transparent_pct,
            diecut_mask_path=diecut_mask_p,
            max_outside_pixels=args.max_outside_pixels,
        )
        report["png_checks"].append(res)
        for fail in res["failures"]:
            overall_failures.append(f"{png_p.name}: {fail}")

    if args.check_same_structure and len(report["psd_checks"]) >= 2:
        struct_res = check_same_psd_structure(report["psd_checks"], ignore_parens=args.ignore_parens)
        report["structure_check"] = struct_res
        if not struct_res["ok"]:
            for m in struct_res["mismatches"]:
                overall_failures.append(f"Structure mismatch in {m['file']}: {m['detail']}")

    # Strip internal _skeleton arrays before optional JSON dump
    for item in report["psd_checks"]:
        item.pop("_skeleton", None)

    if args.validate_agent:
        target_agent_dir = psd_dir or (psd_targets[0].parent if psd_targets else None)
        if target_agent_dir is None:
            overall_failures.append("--validate-agent requested but no PSD directory resolved.")
        else:
            order_json_p: Optional[Path] = Path(args.order_json).resolve() if args.order_json else None
            if order_json_p is None:
                cands = [target_agent_dir.parent / "03_psd_assets" / "sample_order_test.json"]
                if jsx_path is not None:
                    cands.insert(0, jsx_path.parent / "sample_order_test.json")
                for cand in cands:
                    if cand.is_file():
                        order_json_p = cand.resolve()
                        break
            agent_res = run_photoshop_agent_validator(target_agent_dir, args.archetype, order_json=order_json_p)
            report["agent_validation"] = agent_res
            if not agent_res["ok"]:
                overall_failures.append(
                    f"photoshop-agent validator failed (rc={agent_res.get('returncode')})"
                )

    report["ok"] = len(overall_failures) == 0

    if args.json_report:
        jp = Path(args.json_report).resolve()
        jp.parent.mkdir(parents=True, exist_ok=True)
        jp.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\n[JSON] Saved report: {jp}")

    print("\n" + "=" * 60)
    if report["ok"]:
        print(
            f"SUMMARY: PASS (PSDs={len(report['psd_checks'])}, "
            f"PNGs={len(report['png_checks'])})"
        )
        return 0

    print(f"SUMMARY: FAIL ({len(overall_failures)} issue(s))")
    for issue in overall_failures:
        print(f"  - {issue}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
