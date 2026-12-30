#!/usr/bin/env python3
"""Automated health, static-guardrail & functional smoke test suite for pod-idea-studio.

Runs offline in < 10 seconds with zero Photoshop COM or Nano Banana API calls:
  1. AST syntax check + `--help` invocation for every Python script in the plugin.
  2. Static ban on `cv2.imread(` / `cv2.imwrite(` across all plugin Python scripts (Unicode safety).
  3. Static ES3 safety lint on `ps_common_es3.jsxinc`.
  4. CLI flag cross-check between `run_and_verify_psd.py` and `validate_with_photoshop_agent.py`.
  5. `pod_style_roulette.py` WCAG contrast verification across all carriers (incl. `keychain`).
  6. `generate_psd_builder.py --allow-missing-assets` + `validate_with_photoshop_agent.py --spec`
     for multi-carrier archetypes (incl. `acrylic_2zone_cut_and_design`).
  7. Temp-dir functional smoke tests for `build_qa_audit_strip.py`, `build_option_sheet.py`
     (`multi_axis`), `generate_dynamic_diecut.py`, and `build_spec_and_howto_cards.py`.
  8. Optional `--doctor` mode: checks repo<->live plugin 1:1 parity, files > 90 MB,
     no tracked `.env`, and neutrality lint on shared knowledge docs.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

REPO_ROOT = Path(__file__).resolve().parent.parent
PLUGIN_REPO = REPO_ROOT / "plugins" / "pod-idea-studio"
PLUGIN_LIVE = Path(os.environ.get("USERPROFILE", "")) / ".gemini" / "config" / "plugins" / "pod-idea-studio"

# Neutrality guard patterns checked ONLY in shared knowledge docs (NOT CHANGELOG / projects / spec 06 table)
NEUTRALITY_FORBIDDEN_PATTERNS = (
    (re.compile(r"\bTOYOTA\b", re.IGNORECASE), "brand name 'TOYOTA'"),
    (re.compile(r"\bTRD\b"), "trademark 'TRD'"),
    (re.compile(r"\bSpotify\b", re.IGNORECASE), "brand name 'Spotify'"),
    (re.compile(r"Olivia\s*&\s*Josh", re.IGNORECASE), "demo customer name 'Olivia & Josh'"),
    (re.compile(r"Maria\s+Johnson", re.IGNORECASE), "demo customer name 'Maria Johnson'"),
    (re.compile(r"D:\\Con Quạ", re.IGNORECASE), "personal disk path"),
    (re.compile(r"2026-12-\d{2}_seller_"), "project slug date prefix"),
)


def _run(cmd: List[str], timeout: int = 30) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)


def check_ast_help_and_cv2() -> List[str]:
    errs: List[str] = []
    scripts = sorted(PLUGIN_REPO.rglob("*.py"))
    if not scripts:
        return ["No Python scripts found in plugins/pod-idea-studio/"]
    for sp in scripts:
        src = sp.read_text(encoding="utf-8")
        try:
            ast.parse(src, filename=str(sp))
        except SyntaxError as exc:
            errs.append(f"AST FAIL {sp.relative_to(REPO_ROOT)}: {exc}")
            continue
        if re.search(r"\bcv2\.(?:imread|imwrite)\s*\(", src):
            errs.append(f"UNICODE I/O BAN {sp.relative_to(REPO_ROOT)}: uses cv2.imread/imwrite")
        # Skip test_gemini_image_api if missing optional google-genai import? Check --help safely
        res = _run([sys.executable, str(sp), "--help"], timeout=20)
        if res.returncode != 0:
            errs.append(f"--help FAIL {sp.relative_to(REPO_ROOT)} (rc={res.returncode}): {res.stderr.strip()[:200]}")
    print(f"[PASS/CHECK] AST + cv2 ban + --help scanned {len(scripts)} script(s)")
    return errs


def check_es3_common() -> List[str]:
    errs: List[str] = []
    jsxinc = PLUGIN_REPO / "skills" / "approved-to-psd-assets" / "scripts" / "ps_common_es3.jsxinc"
    if not jsxinc.is_file():
        return [f"Missing {jsxinc}"]
    for idx, raw in enumerate(jsxinc.read_text(encoding="utf-8").splitlines(), start=1):
        code = re.sub(r"//.*$", "", raw).strip()
        if not code or code.startswith("*") or code.startswith("/*"):
            continue
        if re.search(r"\b(?:let|const)\s+[a-zA-Z_$]", code):
            errs.append(f"ES3 FAIL ps_common_es3.jsxinc:{idx}: let/const")
        if "=>" in code:
            errs.append(f"ES3 FAIL ps_common_es3.jsxinc:{idx}: arrow function")
        if "ElementPlacement.INSIDE" in code:
            errs.append(f"ES3 FAIL ps_common_es3.jsxinc:{idx}: ElementPlacement.INSIDE")
    print("[PASS/CHECK] ES3 lint on ps_common_es3.jsxinc")
    return errs


def check_cli_cross_flags() -> List[str]:
    errs: List[str] = []
    runner = (PLUGIN_REPO / "skills" / "approved-to-psd-assets" / "scripts" / "run_and_verify_psd.py").read_text(encoding="utf-8")
    validator = (PLUGIN_REPO / "skills" / "approved-to-psd-assets" / "scripts" / "validate_with_photoshop_agent.py").read_text(encoding="utf-8")
    for flag in ("--psd-dir", "--archetype", "--order-json"):
        if flag in runner and f'"{flag}"' not in validator:
            errs.append(f"CLI mismatch: run_and_verify_psd.py passes '{flag}' missing from validate_with_photoshop_agent.py")
    print("[PASS/CHECK] Cross-script CLI flags aligned")
    return errs


def check_roulette_wcag() -> List[str]:
    errs: List[str] = []
    script = PLUGIN_REPO / "skills" / "seller-idea-remix" / "scripts" / "pod_style_roulette.py"
    for carrier in ("shirt", "wallet-card", "car-visor", "plaque", "ornament", "mug", "keychain"):
        res = _run([sys.executable, str(script), "--carrier", carrier, "--mode", "mixed", "--density", "auto", "--count", "3", "--json"])
        if res.returncode != 0:
            errs.append(f"Roulette FAIL carrier={carrier}: {res.stderr.strip()[:200]}")
            continue
        data = json.loads(res.stdout)
        rolls = data.get("rolls", data) if isinstance(data, dict) else data
        for r in rolls:
            pt = r.get("palette_tokens") or {}
            if pt.get("ink_contrast", 9.0) < 7.0 or pt.get("muted_contrast", 5.0) < 4.5 or pt.get("accent_contrast", 5.0) < 4.5:
                errs.append(f"WCAG FAIL carrier={carrier}: {pt}")
    print("[PASS/CHECK] pod_style_roulette.py WCAG matrix passed for all 7 carriers")
    return errs


def check_psd_builder_and_validator() -> List[str]:
    errs: List[str] = []
    builder = PLUGIN_REPO / "skills" / "approved-to-psd-assets" / "scripts" / "generate_psd_builder.py"
    validator = PLUGIN_REPO / "skills" / "approved-to-psd-assets" / "scripts" / "validate_with_photoshop_agent.py"
    has_sibling = (REPO_ROOT.parent / "photoshop-agent" / "order_fulfillment" / "domain" / "triage_engine.py").is_file()

    with tempfile.TemporaryDirectory() as td:
        for arch in ("wallet_card_2sides_nobg", "wallet_card_2sides_fullbleed", "shaped_plaque_3d_relief", "acrylic_2zone_cut_and_design"):
            out_dir = Path(td) / arch
            res = _run([sys.executable, str(builder), "--archetype", arch, "--assets-dir", str(out_dir), "--allow-missing-assets"])
            if res.returncode != 0:
                errs.append(f"Builder FAIL {arch}: {res.stderr.strip()[:250]}")
                continue
            spec_p = out_dir / "psd_spec.json"
            order_p = out_dir / "sample_order_test.json"
            if not spec_p.is_file() or not order_p.is_file():
                errs.append(f"Builder missing spec/sample_order for {arch}")
                continue
            if has_sibling:
                vres = _run([sys.executable, str(validator), "--spec", str(spec_p), "--order-json", str(order_p)])
                if vres.returncode != 0:
                    errs.append(f"Validator FAIL {arch}: {(vres.stdout + vres.stderr).strip()[:300]}")
    print(f"[PASS/CHECK] generate_psd_builder + validator ({'with sibling agent' if has_sibling else 'builder-only'})")
    return errs


def check_functional_smoke_tests() -> List[str]:
    errs: List[str] = []
    qa_script = PLUGIN_REPO / "skills" / "seller-idea-remix" / "scripts" / "build_qa_audit_strip.py"
    opt_script = PLUGIN_REPO / "skills" / "shirt-variant-scaler" / "scripts" / "build_option_sheet.py"
    die_script = PLUGIN_REPO / "skills" / "approved-to-psd-assets" / "scripts" / "generate_dynamic_diecut.py"
    card_script = PLUGIN_REPO / "skills" / "shirt-variant-scaler" / "scripts" / "build_spec_and_howto_cards.py"

    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        # Create sample RGBA silhouette & sample RGB competitor strip
        prod = tdir / "sample_art.png"
        im = Image.new("RGBA", (320, 420), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        dr.rounded_rectangle([60, 40, 260, 380], radius=36, fill=(70, 90, 120, 255))
        im.save(prod, "PNG")

        comp = tdir / "comp.png"
        Image.new("RGB", (400, 250), (235, 232, 226)).save(comp, "PNG")

        # 1. QA audit strip (white 200px + mobile 140px + competitor shelf)
        qa_out = tdir / "qa.jpg"
        r1 = _run([sys.executable, str(qa_script), "--input", str(prod), "--competitor-grid", str(comp), "--out", str(qa_out)])
        if r1.returncode != 0 or not qa_out.is_file():
            errs.append(f"QA strip FAIL: {r1.stderr.strip()[:250]}")

        # 2. Dynamic die-cut generator + physical eyelet audit
        cut_out = tdir / "cut.png"
        two_out = tdir / "two_zone.png"
        audit_json = tdir / "diecut_audit.json"
        r2 = _run([sys.executable, str(die_script), "--input", str(prod), "--cut-out", str(cut_out), "--two-zone-out", str(two_out), "--audit-json", str(audit_json)])
        if r2.returncode != 0 or not cut_out.is_file() or not two_out.is_file():
            errs.append(f"Dynamic die-cut FAIL: {r2.stderr.strip()[:250]}")
        elif audit_json.is_file():
            aud = json.loads(audit_json.read_text(encoding="utf-8"))
            if aud.get("hole_art_overlap_px", 1) != 0 or aud.get("status") != "PASS":
                errs.append(f"Dynamic die-cut audit WARN/FAIL: {aud}")

        # 3. Multi-axis option sheet
        cfg_p = tdir / "opt.json"
        cfg_p.write_text(
            json.dumps({
                "layout": "multi_axis",
                "title": "OPTIONS TEST",
                "canvas_width": 1200,
                "sections": [
                    {"heading": "Finish", "cols": 2, "tile_aspect": 1.0, "items": [{"number": "1", "label": "Dark", "image": str(prod)}, {"number": "2", "label": "Light", "image": str(prod)}]},
                    {"heading": "Style", "cols": 2, "tile_aspect": 1.0, "items": [{"number": "A", "label": "Color", "image": str(prod)}, {"number": "B", "label": "B&W", "image": str(prod)}]},
                ],
            }),
            encoding="utf-8",
        )
        opt_out = tdir / "opt.jpg"
        r3 = _run([sys.executable, str(opt_script), "--config", str(cfg_p), "--output", str(opt_out)])
        if r3.returncode != 0 or not opt_out.is_file():
            errs.append(f"Option sheet multi_axis FAIL: {r3.stderr.strip()[:250]}")

        # 4. Size Spec & Before-After cards
        sz_out = tdir / "size_spec.jpg"
        ba_out = tdir / "before_after.jpg"
        r4 = _run([sys.executable, str(card_script), "size-spec", "--product", str(prod), "--width-in", "2.0", "--height-in", "3.0", "--thickness-mm", "3.0", "--anchor", "quarter", "--bullet", "Clear Cast Acrylic", "--out", str(sz_out)])
        r5 = _run([sys.executable, str(card_script), "before-after", "--before", str(comp), "--after", str(prod), "--title", "HOW IT WORKS", "--out", str(ba_out)])
        if r4.returncode != 0 or not sz_out.is_file():
            errs.append(f"size-spec card FAIL: {r4.stderr.strip()[:250]}")
        if r5.returncode != 0 or not ba_out.is_file():
            errs.append(f"before-after card FAIL: {r5.stderr.strip()[:250]}")

    print("[PASS/CHECK] Functional smoke tests (QA strip, dynamic die-cut, multi-axis option sheet, spec & how-to cards)")
    return errs


def _file_map(root: Path) -> Dict[str, str]:
    out: Dict[str, str] = {}
    if not root.is_dir():
        return out
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        if "__pycache__" in p.parts or p.suffix.lower() == ".pyc":
            continue
        rel = str(p.relative_to(root)).replace("\\", "/")
        h = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
        out[rel] = h
    return out


def check_doctor() -> List[str]:
    errs: List[str] = []
    # 1. Repo <-> Live plugin parity
    if PLUGIN_LIVE.is_dir():
        m_repo = _file_map(PLUGIN_REPO)
        m_live = _file_map(PLUGIN_LIVE)
        if m_repo != m_live:
            only_repo = sorted(set(m_repo) - set(m_live))
            only_live = sorted(set(m_live) - set(m_repo))
            diff = sorted(k for k in (set(m_repo) & set(m_live)) if m_repo[k] != m_live[k])
            errs.append(f"Plugin parity mismatch! repo_only={only_repo}, live_only={only_live}, changed={diff}")
        else:
            print(f"[DOCTOR OK] Plugin repo <-> live exact 1:1 parity ({len(m_repo)} files)")
    else:
        print(f"[DOCTOR SKIP] Live plugin folder not found: {PLUGIN_LIVE}")

    # 2. Check for tracked .env or files > 90 MB (excluding gitignored)
    tracked_env = _run(["git", "-C", str(REPO_ROOT), "ls-files", "--", ".env", "**/.env"]).stdout.strip()
    if tracked_env:
        errs.append(f"SECURITY FAIL: .env tracked in git: {tracked_env}")
    status_res = _run(["git", "-C", str(REPO_ROOT), "ls-files", "-co", "--exclude-standard"])
    oversized: List[Tuple[str, float]] = []
    for line in status_res.stdout.splitlines():
        rel = line.strip()
        if not rel:
            continue
        fp = REPO_ROOT / rel
        if fp.is_file():
            mb = fp.stat().st_size / (1024 * 1024)
            if mb > 90.0:
                oversized.append((rel, round(mb, 2)))
    if oversized:
        errs.append(f"SIZE FAIL (>90MB): {oversized}")
    else:
        print("[DOCTOR OK] No non-ignored files > 90 MB and zero tracked .env")

    # 3. Neutrality lint on shared knowledge markdown docs
    knowledge_files: List[Path] = []
    knowledge_files.extend(PLUGIN_REPO.rglob("*.md"))
    knowledge_files.extend((REPO_ROOT / "reference-packs").rglob("*.md"))
    for idx in ("01-", "02-", "03-", "04-", "05-"):
        knowledge_files.extend((REPO_ROOT / "docs" / "spec").glob(f"{idx}*.md"))
    for kf in sorted(set(knowledge_files)):
        txt = kf.read_text(encoding="utf-8")
        for pat, desc in NEUTRALITY_FORBIDDEN_PATTERNS:
            if pat.search(txt):
                errs.append(f"NEUTRALITY FAIL {kf.relative_to(REPO_ROOT)}: found {desc}")
    print(f"[DOCTOR OK/CHECK] Neutrality lint scanned {len(set(knowledge_files))} knowledge doc(s)")
    return errs


def main() -> int:
    parser = argparse.ArgumentParser(description="Health & smoke test suite for pod-idea-studio.")
    parser.add_argument("--doctor", action="store_true", help="Also run repo/live parity, size, security & neutrality checks.")
    args = parser.parse_args()

    all_errors: List[str] = []
    all_errors.extend(check_ast_help_and_cv2())
    all_errors.extend(check_es3_common())
    all_errors.extend(check_cli_cross_flags())
    all_errors.extend(check_roulette_wcag())
    all_errors.extend(check_psd_builder_and_validator())
    all_errors.extend(check_functional_smoke_tests())
    if args.doctor:
        all_errors.extend(check_doctor())

    print("=" * 60)
    if all_errors:
        print(f"FAILED ({len(all_errors)} issue(s)):")
        for e in all_errors:
            print(f"  - {e}")
        return 1
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
