#!/usr/bin/env python3
"""Test Google AI Studio / Gemini API image generation via google-genai SDK.

Reads GEMINI_API_KEY from the environment first, then falls back to loading a
local .env file (default: <cwd>/.env or repo-root/.env). Never prints the key.
"""

from __future__ import annotations

import argparse
import base64
import os
import sys
from pathlib import Path
from typing import Any, Optional

PLACEHOLDER_KEY = "your_google_ai_studio_api_key_here"
DEFAULT_MODEL = "models/gemini-nano-banana-3"
DEFAULT_PROMPT = (
    "A minimalist matte black metal wallet card mockup flat lay on warm linen "
    "with subtle brushed steel edges, studio soft light, no text."
)


def parse_dotenv_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw_line in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].strip()
        if "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        if key:
            values[key] = val
    return values


def resolve_api_key(env_file: Optional[Path]) -> tuple[Optional[str], str]:
    env_val = os.environ.get("GEMINI_API_KEY", "").strip()
    if env_val and env_val != PLACEHOLDER_KEY:
        return env_val, "environment variable GEMINI_API_KEY"

    candidates: list[Path] = []
    if env_file is not None:
        candidates.append(env_file)
    else:
        candidates.append(Path.cwd() / ".env")
        script_path = Path(__file__).resolve()
        for parent in script_path.parents:
            cand = parent / ".env"
            if cand not in candidates:
                candidates.append(cand)

    for cand in candidates:
        parsed = parse_dotenv_file(cand)
        key = parsed.get("GEMINI_API_KEY", "").strip()
        if key == PLACEHOLDER_KEY:
            return None, f"{cand} (still contains placeholder value)"
        if key:
            return key, str(cand)

    return None, "not found"


def _iter_children(obj: Any) -> list[tuple[str, Any]]:
    if obj is None:
        return []
    if isinstance(obj, dict):
        return list(obj.items())
    if isinstance(obj, (list, tuple)):
        return [(str(i), v) for i, v in enumerate(obj)]
    if hasattr(obj, "model_dump"):
        try:
            dumped = obj.model_dump()
            if isinstance(dumped, dict):
                return list(dumped.items())
        except Exception:
            pass
    if hasattr(obj, "__dict__"):
        return list(vars(obj).items())
    return []


def _extract_images_and_texts(
    obj: Any,
    images: list[tuple[bytes, str]],
    texts: list[str],
    seen: set[int],
) -> None:
    if obj is None or isinstance(obj, (str, int, float, bool, bytes)):
        return
    obj_id = id(obj)
    if obj_id in seen:
        return
    seen.add(obj_id)

    data_dict: Optional[dict[str, Any]] = None
    if isinstance(obj, dict):
        data_dict = obj
    elif hasattr(obj, "model_dump"):
        try:
            dumped = obj.model_dump()
            if isinstance(dumped, dict):
                data_dict = dumped
        except Exception:
            data_dict = None
    elif hasattr(obj, "__dict__"):
        data_dict = vars(obj)

    if data_dict is not None:
        # Handle inline image payloads across SDK variants.
        mime = str(
            data_dict.get("mime_type")
            or data_dict.get("mimeType")
            or data_dict.get("media_type")
            or ""
        )
        raw_data = data_dict.get("data")
        if mime.startswith("image/") and raw_data:
            if isinstance(raw_data, bytes):
                images.append((raw_data, mime))
                return
            if isinstance(raw_data, str):
                try:
                    images.append((base64.b64decode(raw_data), mime))
                    return
                except Exception:
                    pass
        if isinstance(raw_data, str) and data_dict.get("type") == "image":
            try:
                images.append((base64.b64decode(raw_data), mime or "image/png"))
                return
            except Exception:
                pass
        if data_dict.get("type") == "text" and isinstance(data_dict.get("text"), str):
            texts.append(data_dict["text"])

    for _, val in _iter_children(obj):
        _extract_images_and_texts(val, images, texts, seen)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Test Gemini API Nano Banana image generation using .env GEMINI_API_KEY."
    )
    parser.add_argument("--env-file", type=Path, default=None, help="Path to .env file.")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Model ID (default: {DEFAULT_MODEL}).")
    parser.add_argument("--prompt", default=DEFAULT_PROMPT, help="Test image prompt.")
    parser.add_argument("--size", default="1K", choices=["1K", "2K", "4K"], help="Output image size.")
    parser.add_argument(
        "--thinking-level",
        default="medium",
        choices=["minimal", "low", "medium", "high", "none"],
        help="thinking_level for interactions API (use 'none' to omit).",
    )
    parser.add_argument(
        "--search",
        action="store_true",
        help="Enable google_search tool like the AI Studio sample snippet.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("test_nano_banana_out.png"),
        help="Output image file path (default: test_nano_banana_out.png).",
    )
    args = parser.parse_args()

    api_key, source = resolve_api_key(args.env_file)
    if not api_key:
        print(f"[ERROR] GEMINI_API_KEY missing or invalid ({source}).", file=sys.stderr)
        print(
            "        Copy .env.example to .env and paste your Google AI Studio key there.",
            file=sys.stderr,
        )
        return 2

    print(f"[OK] Loaded GEMINI_API_KEY from {source} (len={len(api_key)}).")
    print(f"[INFO] Calling interactions.create(model={args.model!r}, image_size={args.size!r}) ...")

    try:
        from google import genai
    except ImportError:
        print("[ERROR] google-genai SDK not installed. Run: pip install -U google-genai", file=sys.stderr)
        return 3

    client = genai.Client(api_key=api_key)

    generation_config: dict[str, Any] = {
        "image_config": {
            "image_size": args.size,
        },
    }
    if args.thinking_level != "none":
        generation_config["thinking_level"] = args.thinking_level

    kwargs: dict[str, Any] = {
        "model": args.model,
        "input": args.prompt,
        "generation_config": generation_config,
        "response_modalities": ["image", "text"],
    }
    if args.search:
        kwargs["tools"] = [{"type": "google_search"}]

    try:
        interaction = client.interactions.create(**kwargs)
    except Exception as exc:
        print(f"[FAIL] API call failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    images: list[tuple[bytes, str]] = []
    texts: list[str] = []
    _extract_images_and_texts(interaction, images, texts, set())

    if texts:
        joined = "\n".join(t.strip() for t in texts if t.strip())
        if joined:
            print(f"[TEXT] {joined[:500]}")

    if not images:
        print("[WARN] Request succeeded, but no image bytes were extracted.")
        steps = getattr(interaction, "steps", None)
        if steps:
            print(f"[DEBUG] Last step type: {type(steps[-1]).__name__}")
            print(f"[DEBUG] Last step repr (truncated): {repr(steps[-1])[:600]}")
        else:
            print(f"[DEBUG] Interaction repr (truncated): {repr(interaction)[:600]}")
        return 4

    img_bytes, mime = images[0]
    ext = ".jpg" if "jpeg" in mime else (".webp" if "webp" in mime else ".png")
    out_path = args.out
    if out_path.suffix.lower() != ext and args.out.name == "test_nano_banana_out.png":
        out_path = out_path.with_suffix(ext)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(img_bytes)
    print(f"[SUCCESS] Saved {len(img_bytes):,} bytes ({mime}) -> {out_path.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
