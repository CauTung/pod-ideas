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
)
STATIC_ANCHOR_NAMES = frozenset({"sunrise", "sunset", "born", "passed"})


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
    }
    order = dict(defaults.get(archetype, defaults["bootleg_shirt"]))
    if sku_override:
        order["sku"] = sku_override
    return order


def spec_variant_to_parsed_psd(spec: Dict[str, Any], variant: Dict[str, Any]) -> Dict[str, Any]:
    """Convert one psd_spec.json variant into photoshop-agent's `parsed` PSD tree dict."""
    w = int(spec["canvas"]["width"])
    h = int(spec["canvas"]["height"])
    layers_top_down: List[Dict[str, Any]] = []

    # build_psd.jsx adds spec["layers"] bottom-to-top, so top-to-bottom is reversed.
    for layer_spec in reversed(spec.get("layers", [])):
        kind = layer_spec["kind"]
        if kind == "png":
            layers_top_down.append({
                "name": layer_spec["layer_name"],
                "kind": "pixel",
                "visible": bool(layer_spec.get("visible", True)),
                "clipping": False,
                "locked": False,
                "has_mask": False,
                "bounds": [90, 0, w - 90, h],
                "children": [],
            })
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
            layers_top_down.append({
                "name": layer_spec["group_name"],
                "kind": "group",
                "visible": True,
                "clipping": False,
                "locked": False,
                "has_mask": False,
                "bounds": [90, 0, w - 90, h],
                "children": children,
            })
        elif kind == "photo_group":
            box = layer_spec.get("demo_box") or {"x_ratio": 0.30, "y_ratio": 0.28, "w_ratio": 0.40, "h_ratio": 0.40}
            x1 = int(round(box["x_ratio"] * w))
            y1 = int(round(box["y_ratio"] * h))
            x2 = int(round((box["x_ratio"] + box["w_ratio"]) * w))
            y2 = int(round((box["y_ratio"] + box["h_ratio"]) * h))
            layers_top_down.append({
                "name": layer_spec.get("name", "Ảnh Khách"),
                "kind": "group",
                "visible": True,
                "clipping": False,
                "locked": False,
                "has_mask": bool(layer_spec.get("bottom_fade_mask")),
                "bounds": [x1, y1, x2, y2],
                "children": [
                    {
                        "name": "DEMO",
                        "kind": "pixel",
                        "visible": bool(layer_spec.get("demo_visible", True)),
                        "clipping": False,
                        "locked": False,
                        "has_mask": False,
                        "bounds": [x1, y1, x2, y2],
                        "children": [],
                    }
                ],
            })
        elif kind == "text_group":
            text_children = []
            for item in layer_spec.get("items", []):
                cx = int(round(item["x_ratio"] * w))
                cy = int(round(item["y_ratio"] * h))
                node = {
                    "name": item["layer_name"],
                    "kind": "text",
                    "visible": True,
                    "clipping": False,
                    "locked": False,
                    "has_mask": False,
                    "bounds": [cx - 400, cy - 60, cx + 400, cy + 60],
                    "text_preview": str(item.get("contents") or ""),
                    "children": [],
                }
                text_children.append(node)
            if layer_spec.get("group_name"):
                layers_top_down.append({
                    "name": layer_spec["group_name"],
                    "kind": "group",
                    "visible": True,
                    "clipping": False,
                    "locked": False,
                    "has_mask": False,
                    "bounds": [0, 0, w, h],
                    "children": text_children,
                })
            else:
                layers_top_down.extend(text_children)

    return {
        "width": w,
        "height": h,
        "version": 1,
        "layers": layers_top_down,
    }


def check_extra_jsx_invariants(spec: Dict[str, Any]) -> List[str]:
    """Check JSX-level rules from ../photoshop-agent/jsx/ not covered by TriageEngine alone."""
    issues: List[str] = []
    archetype = spec.get("archetype", "")

    for layer in spec.get("layers", []):
        if layer.get("kind") == "text_group":
            for item in layer.get("items", []):
                lname = str(item.get("layer_name") or "").strip().lower()
                if lname in STATIC_ANCHOR_NAMES:
                    continue
                contents = str(item.get("contents") or "").strip()
                if any(pat.search(contents) for pat in STATIC_FROZEN_PATTERNS):
                    issues.append(
                        f"Text layer '{item.get('layer_name')}' contents '{contents}' triggers "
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


def run_validation(
    agent_root: Path,
    spec_path: Optional[str],
    psd_dir: Optional[str],
    sku: Optional[str],
    order_json: Optional[str],
) -> int:
    """Execute validation against real photoshop-agent domain & infrastructure modules."""
    sys.path.insert(0, str(agent_root))
    from order_fulfillment.domain.preview_ambiguity import compute_structural_signature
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
    extra_issues: List[str] = []

    if spec_path:
        with open(spec_path, "r", encoding="utf-8") as fh:
            spec = json.load(fh)
        archetype = str(spec.get("archetype") or "bootleg_shirt")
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
    else:
        assert psd_dir is not None
        psd_files = sorted(glob.glob(os.path.join(psd_dir, "*.psd")))
        if not psd_files:
            raise FileNotFoundError(f"No .psd files found in {psd_dir}")
        order_summary = custom_order or default_order_for_archetype("bootleg_shirt", sku)
        print(f"[POST-CHECK BINARY PSD via photoshop-agent] Dir: {psd_dir}")
        print(f"Sibling agent repo: {agent_root}")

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

    unique_sigs = sorted(set(sigs))
    sig_ok = (len(unique_sigs) == 1 and bool(unique_sigs[0]))

    print("-" * 78)
    for fname, tier, mtype, fmode, sig, notes in results:
        print(f"  {fname:<10} | {tier:<6} | {mtype:<24} | {fmode:<17} | sig={sig}")
        for note in notes:
            print(f"             -> {note}")
    print("-" * 78)
    print(f"structural_sig count: {len(unique_sigs)} ({unique_sigs}) -> {'PASS' if sig_ok else 'MISMATCH'}")

    if extra_issues:
        for iss in extra_issues:
            print(f"[JSX CONTRACT FAIL] {iss}")
        return 1

    if has_red or not sig_ok:
        return 1
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate pod-ideas specs or built PSDs directly against sibling ../photoshop-agent."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--spec", help="Path to psd_spec.json for Pre-Photoshop dry-run check")
    group.add_argument("--psd-dir", help="Path to folder containing built *.psd files for binary audit")
    parser.add_argument("--agent-dir", default=None, help="Explicit path to sibling photoshop-agent repo")
    parser.add_argument("--sku", default=None, help="Simulated SKU name (default inferred from archetype)")
    parser.add_argument("--order-json", default=None, help="Optional real HapiTrack order JSON file")
    args = parser.parse_args()

    agent_root = discover_photoshop_agent_root(args.agent_dir)
    rc = run_validation(
        agent_root=agent_root,
        spec_path=args.spec,
        psd_dir=args.psd_dir,
        sku=args.sku,
        order_json=args.order_json,
    )
    sys.exit(rc)


if __name__ == "__main__":
    main()
