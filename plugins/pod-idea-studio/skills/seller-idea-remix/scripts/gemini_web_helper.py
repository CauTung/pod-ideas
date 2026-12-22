#!/usr/bin/env python3
"""Local-only helper for zero-cost Gemini Web handoff (no browser automation).

Features:
- list:    List numbered prompt blocks inside a gemini_web_prompt_pack.md file.
- copy:    Copy a prompt block (or prompt text/file) to Windows clipboard with
           UTF-8 safety, optionally opening the reference folder and/or
           opening https://gemini.google.com/image?hl=vi in the default browser.
- collect: Watch ~/Downloads for newly saved image(s) and copy them into
           target project paths (e.g. 02_concepts/concept_01.png).

Does NOT touch cookies, headless browsers, Playwright, or Google endpoints.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import time
import webbrowser
from pathlib import Path
from typing import Optional

GEMINI_IMAGE_URL = "https://gemini.google.com/image?hl=vi"
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def extract_prompt_blocks(md_path: Path) -> list[tuple[str, str]]:
    """Extract (label, prompt_text) pairs from markdown fenced code blocks."""
    text = md_path.read_text(encoding="utf-8-sig")
    blocks: list[tuple[str, str]] = []
    heading = ""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        m_head = re.match(r"^(#{1,4})\s+(.+?)\s*$", line)
        if m_head:
            heading = m_head.group(2).strip()
            i += 1
            continue
        m_fence = re.match(r"^```(text|prompt|markdown|md|)?\s*$", line.strip(), re.IGNORECASE)
        if m_fence:
            buf: list[str] = []
            i += 1
            while i < len(lines) and not re.match(r"^```\s*$", lines[i].strip()):
                buf.append(lines[i])
                i += 1
            content = "\n".join(buf).strip()
            if content:
                label = heading or f"Prompt {len(blocks) + 1}"
                blocks.append((label, content))
        i += 1
    return blocks


def copy_to_clipboard(text: str) -> None:
    """Copy Unicode text to Windows clipboard reliably (UTF-8 safe)."""
    if sys.platform == "win32":
        # Use PowerShell Set-Clipboard reading UTF-8 from stdin to avoid
        # command-line escaping and code-page corruption for Vietnamese/quotes.
        proc = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                "[Console]::InputEncoding = [System.Text.Encoding]::UTF8; "
                "Set-Clipboard -Value ([Console]::In.ReadToEnd())",
            ],
            input=text.encode("utf-8"),
            check=True,
        )
        _ = proc
        return

    for cmd in (["pbcopy"], ["xclip", "-selection", "clipboard"], ["wl-copy"]):
        if shutil.which(cmd[0]):
            subprocess.run(cmd, input=text.encode("utf-8"), check=True)
            return
    raise RuntimeError("No clipboard utility found on this OS.")


def cmd_list(args: argparse.Namespace) -> int:
    blocks = extract_prompt_blocks(args.pack)
    if not blocks:
        print(f"[WARN] No prompt code blocks found in {args.pack}")
        return 1
    print(f"Found {len(blocks)} prompt block(s) in {args.pack}:")
    for idx, (label, content) in enumerate(blocks, start=1):
        preview = content.replace("\n", " ")[:90]
        print(f"  [{idx}] {label} — {preview}...")
    return 0


def cmd_copy(args: argparse.Namespace) -> int:
    if args.text is not None:
        label = "inline text"
        prompt = args.text.strip()
    elif args.prompt_file is not None:
        label = str(args.prompt_file)
        prompt = args.prompt_file.read_text(encoding="utf-8-sig").strip()
    elif args.pack is not None:
        blocks = extract_prompt_blocks(args.pack)
        if not blocks:
            print(f"[ERROR] No prompt blocks found in {args.pack}", file=sys.stderr)
            return 1
        if args.index < 1 or args.index > len(blocks):
            print(
                f"[ERROR] --index {args.index} out of range (1..{len(blocks)}).",
                file=sys.stderr,
            )
            return 2
        label, prompt = blocks[args.index - 1]
    else:
        print("[ERROR] Provide one of --pack, --prompt-file, or --text.", file=sys.stderr)
        return 2

    if not args.dry_run:
        copy_to_clipboard(prompt)
    print(f"[OK] {'Would copy' if args.dry_run else 'Copied'} prompt [{label}] ({len(prompt)} chars).")

    if args.open_folder is not None:
        folder = args.open_folder.resolve()
        if folder.exists():
            if not args.dry_run and sys.platform == "win32":
                subprocess.Popen(["explorer", str(folder)])
            print(f"[OK] {'Would open' if args.dry_run else 'Opened'} folder: {folder}")
        else:
            print(f"[WARN] Folder does not exist: {folder}")

    if args.open_url:
        if not args.dry_run:
            webbrowser.open(GEMINI_IMAGE_URL)
        print(f"[OK] {'Would open' if args.dry_run else 'Opened'} browser tab: {GEMINI_IMAGE_URL}")
    return 0


def _snapshot_images(watch_dir: Path) -> dict[Path, float]:
    snap: dict[Path, float] = {}
    if not watch_dir.is_dir():
        return snap
    for entry in watch_dir.iterdir():
        if entry.is_file() and entry.suffix.lower() in IMAGE_EXTS:
            try:
                snap[entry] = entry.stat().st_mtime
            except OSError:
                continue
    return snap


def _is_file_stable(path: Path, wait_sec: float = 0.8) -> bool:
    try:
        s1 = path.stat().st_size
        if s1 <= 0:
            return False
        time.sleep(wait_sec)
        s2 = path.stat().st_size
        return s1 == s2 and s2 > 0
    except OSError:
        return False


def cmd_collect(args: argparse.Namespace) -> int:
    watch_dir: Path = args.downloads.resolve()
    if not watch_dir.is_dir():
        print(f"[ERROR] Watch directory does not exist: {watch_dir}", file=sys.stderr)
        return 2

    targets: list[Path] = [Path(t) for t in args.targets]
    baseline = _snapshot_images(watch_dir)
    if args.include_latest:
        # Optionally ignore baseline for the single most recent image.
        newest = max(baseline.items(), key=lambda kv: kv[1], default=None)
        if newest is not None:
            baseline.pop(newest[0], None)

    print(
        f"[INFO] Watching {watch_dir} for {len(targets)} new image(s) "
        f"(timeout={args.timeout}s, mode={'move' if args.move else 'copy'})..."
    )
    print(f"[INFO] Targets: {', '.join(str(t) for t in targets)}")

    deadline = time.time() + args.timeout
    claimed: set[Path] = set()
    idx = 0

    while idx < len(targets) and time.time() < deadline:
        current = _snapshot_images(watch_dir)
        candidates = [
            (path, mtime)
            for path, mtime in current.items()
            if path not in claimed and (path not in baseline or mtime > baseline[path] + 0.01)
        ]
        candidates.sort(key=lambda kv: kv[1])

        for src, mtime in candidates:
            if idx >= len(targets):
                break
            # Skip partial browser downloads.
            if src.name.endswith(".crdownload") or src.name.endswith(".part"):
                continue
            if not _is_file_stable(src):
                continue

            dest = targets[idx]
            dest.parent.mkdir(parents=True, exist_ok=True)
            if args.move:
                shutil.move(str(src), str(dest))
            else:
                shutil.copy2(str(src), str(dest))
            claimed.add(src)
            baseline[src] = mtime
            print(f"[SAVED] {src.name} -> {dest.resolve()}")
            idx += 1

        if idx < len(targets):
            time.sleep(1.0)

    if idx < len(targets):
        print(
            f"[WARN] Timed out after {args.timeout}s. Collected {idx}/{len(targets)} image(s).",
            file=sys.stderr,
        )
        return 1

    print(f"[DONE] Collected all {len(targets)}/{len(targets)} image(s).")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Local zero-cost helper for Gemini Web Prompt Pack (clipboard + Downloads collector)."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List prompt blocks in gemini_web_prompt_pack.md.")
    p_list.add_argument("--pack", type=Path, required=True, help="Path to markdown prompt pack.")
    p_list.set_defaults(func=cmd_list)

    p_copy = sub.add_parser("copy", help="Copy prompt to clipboard and optionally open folder/URL.")
    src_group = p_copy.add_mutually_exclusive_group(required=True)
    src_group.add_argument("--pack", type=Path, help="Path to markdown prompt pack.")
    src_group.add_argument("--prompt-file", type=Path, help="Path to plain text prompt file.")
    src_group.add_argument("--text", help="Inline prompt text.")
    p_copy.add_argument("--index", type=int, default=1, help="1-based prompt block index (for --pack).")
    p_copy.add_argument("--open-folder", type=Path, default=None, help="Folder to open in Explorer.")
    p_copy.add_argument("--open-url", action="store_true", help=f"Open {GEMINI_IMAGE_URL} in default browser.")
    p_copy.add_argument("--dry-run", action="store_true", help="Print actions without modifying clipboard or opening windows.")
    p_copy.set_defaults(func=cmd_copy)

    p_col = sub.add_parser("collect", help="Watch Downloads and copy newly saved image(s) to target paths.")
    p_col.add_argument("--downloads", type=Path, default=Path.home() / "Downloads", help="Downloads folder to watch.")
    p_col.add_argument("--targets", nargs="+", required=True, help="Ordered destination image paths.")
    p_col.add_argument("--timeout", type=int, default=300, help="Max wait seconds (default: 300).")
    p_col.add_argument("--move", action="store_true", help="Move instead of copy from Downloads.")
    p_col.add_argument("--include-latest", action="store_true", help="Also grab the current newest image in Downloads.")
    p_col.set_defaults(func=cmd_collect)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
