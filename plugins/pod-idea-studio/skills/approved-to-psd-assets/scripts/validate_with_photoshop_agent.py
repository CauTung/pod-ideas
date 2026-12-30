"""Cross-repo contract validator against sibling ../photoshop-agent.

Runs the real `analyze_psd_readiness`, `compute_structural_signature`, and
`CompatibilityTriageEngine.evaluate` (plus `inspect_psd_file` for real .psd binaries)
from sibling `../photoshop-agent` without modifying anything in that repository.

Supports two modes:
  1. --spec <psd_spec.json>     : Pre-Photoshop structural dry-run (no Photoshop needed)
  2. --psd-dir <04_psd_output>  : Post-Photoshop binary audit on generated *.psd files
"""

import argparse
import glob
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


KNOWN_SKIN_TOKEN_RE = re.compile(
    r"^(?:light|fair|pale|peach|medium|olive|tan|brown|dark|ebony|white|black|b\d+|s\d+)$",
    re.IGNORECASE,
)
ALLOWED_LETTER_CONTAINER_NAMES = frozenset({
    "alphabet", "a-z", "a to z", "letter", "letters", "initials", "initial",
    "chữ cái", "chu cai", "bảng chữ cái", "bang chu cai",
})
STATIC_FROZEN_PATTERNS = (
    re.compile(r"^all\s+i\s+want\s+this\s+christmas\s+is\b", re.IGNORECASE),
    re.compile(r"^i\s+love\s+my\s+(?:girlfriend|boyfriend|wife|husband|mom|dad|dog|cat)\b", re.IGNORECASE),
    re.compile(r"^best\s+(?:dad|mom|papa|mama|dada|grandpa|grandma|bonus\s+dad)\b", re.IGNORECASE),
    re.compile(r"^in\s+(?:loving\s+)?memory\s+of\b", re.IGNORECASE),
    re.compile(r"^drive\s+safe\b", re.IGNORECASE),
    re.compile(r"^(?:never\s+forgotten|forever\s+in\s+our\s+hearts|always\s+(?:and\s+)?forever)\b", re.IGNORECASE),
    re.compile(r"^(?:beauty\s*&\s*the\s*brunch|mommy(?:['\u2019]s|\s+is)\s+crazy)\b", re.IGNORECASE),
    re.compile(r"^(?:the\s+)?favorite\s+child\b", re.IGNORECASE),
    re.compile(r"^my\s+mind\s+still\s+talks\s+to\s+you\b", re.IGNORECASE),
    re.compile(r"^and\s+my\s+heart\s+still\s+looks\s+for\s+you\b", re.IGNORECASE),
    re.compile(r"^but\s+my\s+soul\s+knows\s+you\s+are\s+at\s+peace\b", re.IGNORECASE),
)
FONT_VARIANT_SLOT_RE = re.compile(r"^font\s*\d+$", re.IGNORECASE)
PER_CHAR_SLOT_RE = re.compile(r"^(?:l|char|letter|ch)[_\-\s]*0*(\d+)(?:[_\-\s].*)?$", re.IGNORECASE)
BW_ADJ_NAME_RE = re.compile(r"^(?:black\s*(?:&|and)\s*white|b\s*&\s*w|đen\s*trắng)(?:\s*\d+|\s+copy(?:\s*\d+)?)?(?:\s*\(.*\))?$", re.IGNORECASE)
PHOTO_GROUP_HINT_RE = re.compile(r"(?:photos?|khung\s*ảnh|ảnh\s*khách|anh\s*khach|file\s*in|custom\s*img)", re.IGNORECASE)
FONT_GROUP_KEY_RE = re.compile(r"^font\s*[-_#]?\s*([0-9a-z]+)\b", re.IGNORECASE)
DESIGNER_NOTE_TEXT_RE = re.compile(
    r"(?:m[oọ]i\s+ng[uư][oờ]i|cho\s+v[aà]o\s+khu\s+[aả]nh|h[oò]a\s+tr[oộ]n|ra\s+[aả]nh\s+m[aẫ]u|nh[oớ]\s+t[aắ]t\s+[dđ]i|kh[oô]ng\s+c[aầ]n\s+s[uử]a|l[uư]u\s+[yý]\s*:|x[oó]a\s+layer\s+n[aà]y)",
    re.IGNORECASE,
)
STATIC_ANCHOR_NAMES = frozenset({"sunrise", "sunset", "born", "passed"})


def configure_utf8_stdio() -> None:
    """Ensure stdout/stderr handle Vietnamese layer names cleanly on Windows."""
    for stream in (sys.stdout, sys.stderr):
        reconf = getattr(stream, "reconfigure", None)
        if callable(reconf):
            try:
                reconf(encoding="utf-8", errors="replace")
            except Exception:
                pass


def discover_photoshop_agent_root(explicit_dir: Optional[str] = None) -> Path:
    """Locate sibling photoshop-agent repository root containing order_fulfillment."""
    candidates: List[Path] = []
    if explicit_dir:
        candidates.append(Path(explicit_dir).resolve())

    script_p = Path(__file__).resolve()
    for anc in (script_p.parents[4], script_p.parents[5], Path.cwd().resolve(), Path.cwd().resolve().parent):
        candidates.append(anc / "photoshop-agent")
        candidates.append(anc)

    seen = set()
    for cand in candidates:
        if cand in seen:
            continue
        seen.add(cand)
        if (cand / "order_fulfillment" / "domain" / "triage_engine.py").is_file():
            return cand

    raise FileNotFoundError(
        "Could not locate sibling 'photoshop-agent' repo (expected ../photoshop-agent/order_fulfillment/domain/triage_engine.py). "
        "Pass --agent-dir explicitly."
    )


def default_order_for_archetype(archetype: str, sku_override: Optional[str]) -> Dict[str, Any]:
    """Synthesize a clean HapiTrack-style order summary matching the archetype."""
    defaults: Dict[str, Dict[str, Any]] = {
        "frame_memorial_cutout_sandwich": {
            "sku": "SHIRT-MEMORIAL-01",
            "title": "Custom Memorial Angel Wings Shirt",
            "custom_fields": {
                "Select Color Design Option": "1 - Gold",
                "Enter Custom Text (Above)": "In Loving Memory",
                "Sunrise Date": "APR 12, 1965",
                "Sunset Date": "JUN 14, 2024",
                "Enter Name": "Maria Johnson",
                "Enter Custom Quote": "FOREVER IN OUR HEARTS",
            },
            "cutout_urls": ["https://example.com/customer_cutout.png"],
            "has_cutout": True,
        },
        "monogram_alphabet": {
            "sku": "SHIRT-MONOGRAM-01",
            "title": "Christmas Plaid Monogram Initial Shirt",
            "custom_fields": {
                "Select Plaid Color": "Red Plaid",
                "Select Letter": "A",
                "Enter Custom Name (Below)": "Andrew",
            },
            "selected_letter": "A",
        },
        "bootleg_shirt": {
            "sku": "SHIRT-BOOTLEG-01",
            "title": "Custom 90s Vintage Bootleg Graphic Tee",
            "custom_fields": {
                "Select Background Color": "Color 1",
                "Enter Custom Text (Above)": "SARAH",
                "Enter Nickname (Below)": "QUEEN",
            },
            "cutout_urls": ["https://example.com/customer_cutout.png"],
            "has_cutout": True,
        },
        "character_skin_variant_toggle": {
            "sku": "SHIRT-COUPLE-01",
            "title": "Personalized Couple Character Shirt",
            "custom_fields": {
                "Select Woman Skin Tone": "Light",
                "Select Man Skin Tone": "Medium",
                "Enter Left Name": "Alex",
                "Enter Right Name": "Emma",
                "Since / Est. Year": "Since 2020",
            },
        },
        "wallet_card_2sides": {
            "sku": "WALLET-CARD-01",
            "title": "Personalized 2-Sided Metal Wallet Insert Card",
            "custom_fields": {
                "Enter Custom Text": "Custom Headline",
                "Enter Subtitle": "Custom Message",
                "Enter Custom Quote": "Custom Back Quote",
                "Enter Name": "Custom Name",
            },
            "has_cutout": False,
        },
        "car_visor_clip": {
            "sku": "CAR-VISOR-01",
            "title": "Personalized Photo Car Visor Clip",
            "custom_fields": {
                "Enter Title": "Custom Song Title",
                "Enter Names & Date": "Name 1 & Name 2",
                "Enter Custom Text": "Custom Message",
            },
            "has_cutout": False,
        },
        "wood_plaque_3d": {
            "sku": "WOOD-PLAQUE-01",
            "title": "Personalized 3D Layered Wood Plaque",
            "custom_fields": {
                "Enter Couple Names": "Name 1 & Name 2",
                "Enter Left Text": "Left Text",
                "Enter Right Text": "Right Text",
            },
            "has_cutout": False,
        },
        "acrylic_keychain": {
            "sku": "KEYCHAIN-ACRYLIC-01",
            "title": "Personalized Acrylic Photo Keychain",
            "custom_fields": {
                "Select Finish": "1 - Dark",
                "Select Photo Style": "Color",
                "Select Font": "Font 1 - Minimal Sans",
                "Enter Custom Text": "Custom Headline",
                "Enter Name or Date": "Name 1 & Name 2",
            },
            "has_cutout": False,
        },
        "acrylic_2zone_cut_and_design": {
            "sku": "KEYCHAIN-ACRYLIC-01",
            "title": "Personalized Acrylic Photo Keychain",
            "custom_fields": {
                "Select Finish": "1 - Dark",
                "Select Photo Style": "Color",
                "Select Font": "Font 1 - Minimal Sans",
                "Enter Custom Text": "Custom Headline",
                "Enter Name or Date": "Name 1 & Name 2",
            },
            "has_cutout": False,
        },
    }
    order = dict(defaults.get(archetype, defaults["bootleg_shirt"]))
    if sku_override:
        order["sku"] = sku_override
    return order


def _build_spec_node_list(spec: Dict[str, Any], variant: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Build top-down parsed PSD layer tree from psd_spec.json supporting nested parent groups & font_groups."""
    w = int(spec["canvas"]["width"])
    h = int(spec["canvas"]["height"])
    root_layers: List[Dict[str, Any]] = []
    group_cache: Dict[str, Dict[str, Any]] = {}

    def _get_or_create_group(path_str: str, visible: bool = True) -> Dict[str, Any]:
        parts = [p.strip() for p in path_str.split("/") if p.strip()]
        cur_list = root_layers
        key_acc = ""
        node: Optional[Dict[str, Any]] = None
        for part in parts:
            key_acc = f"{key_acc}/{part}" if key_acc else part
            if key_acc in group_cache:
                node = group_cache[key_acc]
            else:
                node = {
                    "name": part,
                    "kind": "group",
                    "visible": bool(visible),
                    "clipping": False,
                    "locked": False,
                    "has_mask": False,
                    "bounds": [0, 0, w, h],
                    "children": [],
                }
                group_cache[key_acc] = node
                cur_list.insert(0, node)
            cur_list = node["children"]
        assert node is not None
        return node

    def _append_to_parent(parent_path: str, node: Dict[str, Any], parent_visible: bool = True) -> None:
        if parent_path:
            grp = _get_or_create_group(parent_path, visible=parent_visible)
            grp["children"].insert(0, node)
        else:
            root_layers.insert(0, node)

    # Process bottom-to-top, inserting at index 0 so final list is top-to-bottom.
    for layer_spec in spec.get("layers", []):
        kind = layer_spec["kind"]
        parent_path = str(layer_spec.get("parent_group") or layer_spec.get("group") or "").strip()
        p_vis = bool(layer_spec.get("group_visible", True))
        if kind == "png":
            node = {
                "name": layer_spec["layer_name"],
                "kind": "pixel",
                "visible": bool(layer_spec.get("visible", True)),
                "clipping": bool(layer_spec.get("clip_to_below", False)),
                "locked": False,
                "has_mask": False,
                "bounds": [0, 0, w, h],
                "children": [],
            }
            if layer_spec.get("variant_visibility_key"):
                vkey = str(layer_spec["variant_visibility_key"])
                node["visible"] = bool(variant.get(vkey, layer_spec.get("visible", True)))
            _append_to_parent(parent_path, node, parent_visible=p_vis)
        elif kind == "png_set":
            skey = layer_spec["set_key"]
            items = variant.get("asset_sets", {}).get(skey, [])
            children = [
                {
                    "name": item["layer_name"],
                    "kind": "pixel",
                    "visible": bool(item.get("visible", True)),
                    "clipping": False,
                    "locked": False,
                    "has_mask": False,
                    "bounds": [90, 0, w - 90, h],
                    "children": [],
                }
                for item in items
            ]
            node = {
                "name": layer_spec["group_name"],
                "kind": "group",
                "visible": True,
                "clipping": False,
                "locked": False,
                "has_mask": False,
                "bounds": [90, 0, w - 90, h],
                "children": children,
            }
            _append_to_parent(parent_path, node, parent_visible=p_vis)
        elif kind == "photo_group":
            box = layer_spec.get("box")
            if isinstance(box, list) and len(box) == 4:
                x1, y1, x2, y2 = (int(v) for v in box)
            else:
                rbox = layer_spec.get("demo_box") or {"x_ratio": 0.30, "y_ratio": 0.28, "w_ratio": 0.40, "h_ratio": 0.40}
                x1 = int(round(rbox["x_ratio"] * w))
                y1 = int(round(rbox["y_ratio"] * h))
                x2 = int(round((rbox["x_ratio"] + rbox["w_ratio"]) * w))
                y2 = int(round((rbox["y_ratio"] + rbox["h_ratio"]) * h))
            children = []
            if layer_spec.get("bw_adjustment"):
                children.append({
                    "name": "Black & White",
                    "kind": "adjustment",
                    "visible": bool(variant.get("bw_default", False)),
                    "clipping": True,
                    "locked": False,
                    "has_mask": False,
                    "bounds": [x1, y1, x2, y2],
                    "children": [],
                })
            if layer_spec.get("sample_asset_key"):
                children.append({
                    "name": "PHOTO_1_IMAGE",
                    "kind": "pixel",
                    "visible": True,
                    "clipping": True,
                    "locked": False,
                    "has_mask": False,
                    "bounds": [x1, y1, x2, y2],
                    "children": [],
                })
                children.append({
                    "name": "PHOTO_1_MASK",
                    "kind": "pixel",
                    "visible": True,
                    "clipping": False,
                    "locked": False,
                    "has_mask": False,
                    "bounds": [x1, y1, x2, y2],
                    "children": [],
                })
            else:
                children.append({
                    "name": "DEMO",
                    "kind": "pixel",
                    "visible": bool(layer_spec.get("demo_visible", True)),
                    "clipping": False,
                    "locked": False,
                    "has_mask": False,
                    "bounds": [x1, y1, x2, y2],
                    "children": [],
                })
            node = {
                "name": layer_spec.get("name", "Ảnh Khách"),
                "kind": "group",
                "visible": True,
                "clipping": False,
                "locked": False,
                "has_mask": bool(layer_spec.get("bottom_fade_mask")),
                "bounds": [x1, y1, x2, y2],
                "children": children,
            }
            _append_to_parent(parent_path, node, parent_visible=p_vis)
        elif kind == "text_group":
            text_children = []
            for item in layer_spec.get("items", []):
                cx = int(round(item["x_ratio"] * w))
                cy = int(round(item["y_ratio"] * h))
                text_children.append({
                    "name": item["layer_name"],
                    "kind": "text",
                    "visible": True,
                    "clipping": False,
                    "locked": False,
                    "has_mask": False,
                    "bounds": [max(0, cx - 260), max(0, cy - 40), min(w, cx + 260), min(h, cy + 40)],
                    "text_preview": str(item.get("contents") or ""),
                    "children": [],
                })
            gname = str(layer_spec.get("group_name") or "").strip()
            if gname:
                full_path = f"{parent_path}/{gname}" if parent_path else gname
                grp = _get_or_create_group(full_path, visible=True)
                for tc in reversed(text_children):
                    grp["children"].insert(0, tc)
            else:
                for tc in reversed(text_children):
                    _append_to_parent(parent_path, tc, parent_visible=p_vis)
        elif kind == "font_groups":
            outer_name = str(layer_spec.get("group_name") or "Text").strip()
            full_outer = f"{parent_path}/{outer_name}" if parent_path else outer_name
            outer_grp = _get_or_create_group(full_outer, visible=True)
            for fg in layer_spec.get("fonts", []):
                fg_children = []
                for item in fg.get("items", []):
                    cx = int(round(item["x_ratio"] * w))
                    cy = int(round(item["y_ratio"] * h))
                    fg_children.append({
                        "name": item["layer_name"],
                        "kind": "text",
                        "visible": True,
                        "clipping": False,
                        "locked": False,
                        "has_mask": False,
                        "bounds": [max(0, cx - 260), max(0, cy - 30), min(w, cx + 260), min(h, cy + 30)],
                        "text_preview": str(item.get("contents") or ""),
                        "children": [],
                    })
                outer_grp["children"].append({
                    "name": fg["group_name"],
                    "kind": "group",
                    "visible": bool(fg.get("visible", False)),
                    "clipping": False,
                    "locked": False,
                    "has_mask": False,
                    "bounds": [0, 0, w, h],
                    "children": fg_children,
                })
    return root_layers


def spec_variant_to_parsed_psd(spec: Dict[str, Any], variant: Dict[str, Any]) -> Dict[str, Any]:
    """Convert one psd_spec.json variant into photoshop-agent's `parsed` PSD tree dict."""
    w = int(spec["canvas"]["width"])
    h = int(spec["canvas"]["height"])
    return {
        "width": w,
        "height": h,
        "version": 1,
        "layers": _build_spec_node_list(spec, variant),
    }


def check_extra_jsx_invariants(spec: Dict[str, Any]) -> List[str]:
    """Check JSX-level rules from ../photoshop-agent/jsx/ not covered by TriageEngine alone."""
    issues: List[str] = []
    archetype = spec.get("archetype", "")

    for layer in spec.get("layers", []):
        if layer.get("kind") == "text_group":
            for item in layer.get("items", []):
                lname = str(item.get("layer_name") or "").strip()
                lname_low = lname.lower()
                if lname_low in STATIC_ANCHOR_NAMES or FONT_VARIANT_SLOT_RE.match(lname):
                    continue
                contents = str(item.get("contents") or "").strip()
                if DESIGNER_NOTE_TEXT_RE.search(f"{lname} {contents}"):
                    issues.append(
                        f"Text layer '{lname}' appears to contain designer instruction notes: '{contents}'."
                    )
                if any(pat.search(contents) for pat in STATIC_FROZEN_PATTERNS):
                    issues.append(
                        f"Text layer '{lname}' contents '{contents}' triggers "
                        "photoshop-agent isProtectedStaticDesignText() freeze!"
                    )
        elif layer.get("kind") == "png_set":
            gname = str(layer.get("group_name") or "").strip().lower()
            if archetype == "monogram_alphabet" and gname not in ALLOWED_LETTER_CONTAINER_NAMES:
                issues.append(
                    f"Letter group '{layer.get('group_name')}' is outside smart_object_scanner.jsx "
                    "whitelist (expected 'Alphabet' / 'A-Z' / 'Letters' / 'Initials')."
                )

    if archetype == "character_skin_variant_toggle":
        for var in spec.get("variants", []):
            for skey, items in var.get("asset_sets", {}).items():
                for item in items:
                    if not KNOWN_SKIN_TOKEN_RE.match(str(item.get("layer_name") or "").strip()):
                        issues.append(
                            f"Skin layer '{item.get('layer_name')}' in '{skey}' does not match "
                            "color_toggle.jsx _isKnownSkinToneToken (expected Light/Medium/Tan/Dark/etc.)."
                        )
    return issues


def _check_bw_adjustment_clipping(layers: List[Dict[str, Any]], in_photo_group: bool = False) -> List[str]:
    """Flag unclipped Black & White adjustment layers inside photo containers."""
    warnings: List[str] = []
    for node in layers or []:
        kind = str(node.get("kind") or "").lower()
        name = str(node.get("name") or "").strip()
        if kind == "group":
            is_pg = in_photo_group or bool(PHOTO_GROUP_HINT_RE.search(name))
            warnings.extend(_check_bw_adjustment_clipping(node.get("children") or [], is_pg))
        elif in_photo_group and BW_ADJ_NAME_RE.match(name) and kind not in ("text", "smart_object", "smartobject"):
            if not bool(node.get("clipping", False)):
                warnings.append(
                    f"Adjustment layer '{name}' inside photo group is NOT clipped (grouped=false); it may desaturate text/background."
                )
    return warnings


def _detect_per_char_text_groups(layers: List[Dict[str, Any]]) -> List[str]:
    """Detect groups containing >= 3 sequential per-character Live Text layers (Spec 074 FR-186)."""
    notices: List[str] = []
    for node in layers or []:
        if str(node.get("kind") or "").lower() != "group":
            continue
        children = node.get("children") or []
        slot_indices = set()
        long_samples = 0
        for ch in children:
            if str(ch.get("kind") or "").lower() != "text" or not bool(ch.get("visible", True)):
                continue
            m = PER_CHAR_SLOT_RE.match(str(ch.get("name") or "").strip())
            if m:
                slot_indices.add(int(m.group(1)))
                txt = str(ch.get("text_preview") or ch.get("text") or "").strip()
                if len(txt) > 2:
                    long_samples += 1
        if len(slot_indices) >= 3:
            if long_samples == 0:
                notices.append(
                    f"[PER-CHAR LIVE TEXT] Group '{node.get('name')}' ({len(slot_indices)} slots) "
                    "is compatible with Spec 074 FR-186 auto-distribution."
                )
            else:
                notices.append(
                    f"[PER-CHAR LIVE TEXT] Group '{node.get('name')}' has {len(slot_indices)} numbered slots "
                    f"but {long_samples} slot(s) hold >2 chars (verify manually before auto-run)."
                )
        notices.extend(_detect_per_char_text_groups(children))
    return notices


def _collect_font_group_keys(layers: List[Dict[str, Any]]) -> List[str]:
    keys: List[str] = []
    for node in layers or []:
        if str(node.get("kind") or "").lower() != "group":
            continue
        nm = str(node.get("name") or "").strip()
        m = FONT_GROUP_KEY_RE.match(nm)
        if m:
            keys.append(m.group(1).lower())
        keys.extend(_collect_font_group_keys(node.get("children") or []))
    return keys


def _check_font_option_against_psd(order_summary: Dict[str, Any], layers: List[Dict[str, Any]]) -> List[str]:
    """Verify Select Font values (including descriptive labels like 'Font 2 - Script') resolve to PSD Font N groups."""
    warnings: List[str] = []
    avail = sorted(set(_collect_font_group_keys(layers)))
    if len(avail) < 2:
        return warnings
    cf = order_summary.get("custom_fields") or {}
    for fk, fv in cf.items():
        if "font" not in str(fk).lower():
            continue
        val = str(fv or "").strip()
        if not val:
            continue
        m_num = re.match(r"^(?:font|style|mẫu\s*chữ)?\s*[-_#]?\s*(\d+)\b", val, re.IGNORECASE)
        m_short = re.match(r"^(?:font|style)?\s*[-_#]?\s*([0-9a-z]+)$", val, re.IGNORECASE)
        token = (m_num.group(1) if m_num else (m_short.group(1) if m_short else "")).lower()
        if token and token not in avail:
            warnings.append(
                f"Order field '{fk}: {val}' resolved font key '{token}', which is missing from PSD font groups {avail}."
            )
    return warnings


def _iter_binary_text_warnings(layers: List[Dict[str, Any]], parent_visible: bool = True) -> List[str]:
    """Scan binary PSD layer tree for visible frozen static text or designer note text."""
    warnings: List[str] = []
    for node in layers or []:
        eff_vis = parent_visible and bool(node.get("visible", True))
        if not eff_vis:
            continue
        kind = str(node.get("kind") or "").lower()
        name = str(node.get("name") or "").strip()
        if kind == "group":
            warnings.extend(_iter_binary_text_warnings(node.get("children") or [], eff_vis))
            continue
        if kind == "text":
            txt = str(node.get("text_preview") or node.get("text") or "").strip()
            if name.lower() in STATIC_ANCHOR_NAMES or FONT_VARIANT_SLOT_RE.match(name):
                continue
            if DESIGNER_NOTE_TEXT_RE.search(f"{name} {txt}"):
                warnings.append(f"Visible designer-note text layer '{name}': '{txt}'")
            if txt and any(pat.search(txt) for pat in STATIC_FROZEN_PATTERNS):
                warnings.append(
                    f"Visible text layer '{name}' sample '{txt}' matches isProtectedStaticDesignText() freeze."
                )
    return warnings


def _psd_info_to_qc_state(psd_info: Dict[str, Any]) -> Dict[str, Any]:
    """Translate inspect_psd_file() tree dict into qc_rules.evaluate_tier1_qc() ps_state schema."""

    def _convert(node: Dict[str, Any]) -> Dict[str, Any]:
        raw_kind = str(node.get("kind") or "").lower()
        bounds = list(node.get("bounds") or [0, 0, 0, 0])
        if raw_kind == "group":
            return {
                "name": str(node.get("name") or ""),
                "type": "LayerSet",
                "visible": bool(node.get("visible", True)),
                "grouped": bool(node.get("clipping", False)),
                "bounds": bounds,
                "layers": [_convert(ch) for ch in (node.get("children") or [])],
            }
        if raw_kind == "text":
            qc_kind = "TEXT"
        elif raw_kind in ("smart_object", "smartobject"):
            qc_kind = "SMARTOBJECT"
        elif "solid" in raw_kind:
            qc_kind = "SOLIDFILL"
        else:
            qc_kind = "NORMAL"
        return {
            "name": str(node.get("name") or ""),
            "type": "ArtLayer",
            "kind": qc_kind,
            "visible": bool(node.get("visible", True)),
            "grouped": bool(node.get("clipping", False)),
            "bounds": bounds,
            "text": str(node.get("text_preview") or node.get("text") or ""),
        }

    return {
        "outer_doc": {
            "width": int(psd_info.get("width") or 0),
            "height": int(psd_info.get("height") or 0),
            "layers": [_convert(n) for n in (psd_info.get("layers") or [])],
        }
    }


def run_validation(
    agent_root: Path,
    spec_path: Optional[str],
    psd_dir: Optional[str],
    sku: Optional[str],
    order_json: Optional[str],
    archetype_override: Optional[str] = None,
    run_qc: bool = True,
) -> int:
    """Execute validation against real photoshop-agent domain & infrastructure modules."""
    sys.path.insert(0, str(agent_root))
    from order_fulfillment.domain.preview_ambiguity import compute_structural_signature
    from order_fulfillment.domain.qc_rules import evaluate_tier1_qc
    from order_fulfillment.domain.triage_engine import CompatibilityTriageEngine
    from order_fulfillment.infrastructure.photoshop.psd_inspector import (
        analyze_psd_readiness,
        inspect_psd_file,
    )

    custom_order: Optional[Dict[str, Any]] = None
    if order_json:
        with open(order_json, "r", encoding="utf-8") as fh:
            custom_order = json.load(fh)

    results: List[Tuple[str, str, str, str, str, List[str]]] = []
    sigs: List[str] = []
    has_red = False
    qc_hard_fail = False
    extra_issues: List[str] = []
    binary_warnings: List[Tuple[str, str]] = []
    contract_notices: List[Tuple[str, str]] = []
    qc_reports: List[Tuple[str, str, List[Dict[str, Any]]]] = []

    if spec_path:
        with open(spec_path, "r", encoding="utf-8") as fh:
            spec = json.load(fh)
        archetype = str(archetype_override or spec.get("archetype") or "bootleg_shirt")
        order_summary = custom_order or default_order_for_archetype(archetype, sku)
        extra_issues.extend(check_extra_jsx_invariants(spec))

        print(f"[PRE-CHECK via photoshop-agent] Spec: {spec_path}")
        print(f"Sibling agent repo: {agent_root}")
        print(f"Archetype: {archetype} | Simulated SKU: {order_summary['sku']}")

        for var in spec.get("variants", []):
            parsed = spec_variant_to_parsed_psd(spec, var)
            audit = analyze_psd_readiness(parsed, sku=str(order_summary["sku"]))
            psd_info = {
                "file_name": var["filename"],
                "width": parsed["width"],
                "height": parsed["height"],
                "layers": parsed["layers"],
                "audit": audit,
            }
            sig = compute_structural_signature(psd_info)
            verdict = CompatibilityTriageEngine.evaluate(order_summary, psd_info)
            sigs.append(sig)
            if verdict.tier.value == "red":
                has_red = True
            results.append((
                var["filename"],
                verdict.tier.value.upper(),
                verdict.matched_type_id,
                verdict.fulfill_mode,
                sig,
                list(verdict.reasons) + list(verdict.warnings),
            ))
            for bw_msg in _check_bw_adjustment_clipping(parsed["layers"]):
                binary_warnings.append((var["filename"], bw_msg))
            for f_msg in _check_font_option_against_psd(order_summary, parsed["layers"]):
                binary_warnings.append((var["filename"], f_msg))
            for pc_msg in _detect_per_char_text_groups(parsed["layers"]):
                contract_notices.append((var["filename"], pc_msg))
    else:
        assert psd_dir is not None
        psd_files = sorted(glob.glob(os.path.join(psd_dir, "*.psd")))
        if not psd_files:
            raise FileNotFoundError(f"No .psd files found in {psd_dir}")
        eff_archetype = archetype_override or "bootleg_shirt"
        order_summary = custom_order or default_order_for_archetype(eff_archetype, sku)
        print(f"[POST-CHECK BINARY PSD via photoshop-agent] Dir: {psd_dir}")
        print(f"Sibling agent repo: {agent_root}")
        print(f"Archetype preset: {eff_archetype} | Simulated SKU: {order_summary['sku']}")

        non_shirt_archetypes = {"wallet_card_2sides", "car_visor_clip", "wood_plaque_3d", "acrylic_keychain", "acrylic_2zone_cut_and_design"}
        for pfile in psd_files:
            psd_info = inspect_psd_file(Path(pfile), sku=str(order_summary["sku"]))
            sig = compute_structural_signature(psd_info)
            verdict = CompatibilityTriageEngine.evaluate(order_summary, psd_info)
            sigs.append(sig)
            if verdict.tier.value == "red":
                has_red = True
            results.append((
                os.path.basename(pfile),
                verdict.tier.value.upper(),
                verdict.matched_type_id,
                verdict.fulfill_mode,
                sig,
                list(verdict.reasons) + list(verdict.warnings),
            ))
            for bw in _iter_binary_text_warnings(psd_info.get("layers") or []):
                binary_warnings.append((os.path.basename(pfile), bw))
            for bw_adj in _check_bw_adjustment_clipping(psd_info.get("layers") or []):
                binary_warnings.append((os.path.basename(pfile), bw_adj))
            for f_msg in _check_font_option_against_psd(order_summary, psd_info.get("layers") or []):
                binary_warnings.append((os.path.basename(pfile), f_msg))
            for pc_msg in _detect_per_char_text_groups(psd_info.get("layers") or []):
                contract_notices.append((os.path.basename(pfile), pc_msg))

            if run_qc:
                qc_state = _psd_info_to_qc_state(psd_info)
                qc_res = evaluate_tier1_qc(
                    qc_state,
                    expected_photo_count=0,
                    expected_text_count=0,
                )
                filtered = [
                    iss for iss in (qc_res.get("issues") or [])
                    if str(iss.get("category") or "") != "placeholder_leaked"
                ]
                status = "PASS"
                if filtered:
                    hard_cats = {"clipping_base_hidden", "bg_zorder", "no_canvas_overflow"}
                    has_hard = any(
                        str(iss.get("category") or "") in hard_cats
                        and str(iss.get("severity") or "").lower() == "high"
                        for iss in filtered
                    )
                    if has_hard and eff_archetype not in non_shirt_archetypes:
                        status = "FAIL"
                        qc_hard_fail = True
                    elif has_hard:
                        status = "FAIL"
                        qc_hard_fail = True
                    else:
                        status = "WARN"
                qc_reports.append((os.path.basename(pfile), status, filtered))

    unique_sigs = sorted(set(sigs))
    sig_ok = (len(unique_sigs) == 1 and bool(unique_sigs[0]))

    print("-" * 78)
    for fname, tier, mtype, fmode, sig, notes in results:
        print(f"  {fname:<36} | {tier:<6} | {mtype:<24} | {fmode:<17} | sig={sig}")
        for note in notes:
            print(f"             -> {note}")
    print("-" * 78)
    print(f"structural_sig count: {len(unique_sigs)} ({unique_sigs}) -> {'PASS' if sig_ok else 'MISMATCH'}")

    if contract_notices:
        for nfile, nmsg in contract_notices:
            print(f"  {nfile}: {nmsg}")

    if binary_warnings:
        print(f"[TEXT/CONTRACT WARN] {len(binary_warnings)} finding(s):")
        for bfile, msg in binary_warnings:
            print(f"  - {bfile}: {msg}")

    if qc_reports:
        print("[TIER-1 QC via photoshop-agent qc_rules.evaluate_tier1_qc]")
        for qfile, qstatus, qissues in qc_reports:
            print(f"  [{qstatus}] {qfile} ({len(qissues)} issue(s))")
            for iss in qissues:
                sev = str(iss.get("severity") or "info").upper()
                cat = str(iss.get("category") or "")
                lname = str(iss.get("layer_name") or "")
                msg = str(iss.get("message") or "")
                print(f"      - [{sev}] {cat} ({lname}): {msg}")

    if extra_issues:
        for iss in extra_issues:
            print(f"[JSX CONTRACT FAIL] {iss}")
        return 1

    if has_red or not sig_ok or qc_hard_fail:
        return 1
    return 0


def main() -> None:
    configure_utf8_stdio()
    parser = argparse.ArgumentParser(
        description="Validate pod-ideas specs or built PSDs directly against sibling ../photoshop-agent."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--spec", help="Path to psd_spec.json for Pre-Photoshop dry-run check")
    group.add_argument("--psd-dir", help="Path to folder containing built *.psd files for binary audit")
    parser.add_argument("--agent-dir", default=None, help="Explicit path to sibling photoshop-agent repo")
    parser.add_argument("--sku", default=None, help="Simulated SKU name (default inferred from archetype)")
    parser.add_argument(
        "--archetype",
        default=None,
        help="Optional archetype preset (bootleg_shirt, frame_memorial_cutout_sandwich, monogram_alphabet, character_skin_variant_toggle, wallet_card_2sides, car_visor_clip, wood_plaque_3d, acrylic_keychain, acrylic_2zone_cut_and_design)",
    )
    parser.add_argument("--order-json", default=None, help="Optional real HapiTrack order JSON file")
    parser.add_argument("--no-qc", action="store_true", help="Skip Tier-1 geometry QC check on --psd-dir")
    args = parser.parse_args()

    agent_root = discover_photoshop_agent_root(args.agent_dir)
    rc = run_validation(
        agent_root=agent_root,
        spec_path=args.spec,
        psd_dir=args.psd_dir,
        sku=args.sku,
        order_json=args.order_json,
        archetype_override=args.archetype,
        run_qc=(not args.no_qc),
    )
    sys.exit(rc)


if __name__ == "__main__":
    main()
