#!/usr/bin/env python3
"""Verify tantra-ui-web WASM artifacts match between src/lib/wasm and public/wasm
and match the pinned SHA-256 of the committed tantra-ui-wasm build.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_WASM_DIR = ROOT / "tantra-ui-web" / "src" / "lib" / "wasm"
PUBLIC_WASM_DIR = ROOT / "tantra-ui-web" / "public" / "wasm"

WASM_FILES = (
    "tantra_ui_wasm_bg.wasm",
    "tantra_ui_wasm_bg.wasm.d.ts",
    "tantra_ui_wasm.d.ts",
    "tantra_ui_wasm.js",
)

# Pinned SHA-256 of tantra_ui_wasm_bg.wasm from `npm --prefix tantra-ui-web run wasm:build`.
PINNED_WASM_SHA256 = "a3a843a3685cf113899af8aedbce8b70ce0f7d369234c6b237f16188468032b1"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    errors: list[str] = []
    wasm_hash = ""

    for name in WASM_FILES:
        src_path = SRC_WASM_DIR / name
        pub_path = PUBLIC_WASM_DIR / name
        if not src_path.is_file():
            errors.append(f"missing {src_path.relative_to(ROOT)}")
            continue
        if not pub_path.is_file():
            errors.append(f"missing {pub_path.relative_to(ROOT)}")
            continue
        src_h = sha256(src_path)
        pub_h = sha256(pub_path)
        if src_h != pub_h:
            errors.append(
                f"drift between {src_path.relative_to(ROOT)} ({src_h[:12]}) "
                f"and {pub_path.relative_to(ROOT)} ({pub_h[:12]})"
            )
        if name == "tantra_ui_wasm_bg.wasm":
            wasm_hash = src_h

    if wasm_hash and wasm_hash != PINNED_WASM_SHA256:
        errors.append(
            f"tantra_ui_wasm_bg.wasm sha256 {wasm_hash} != pinned {PINNED_WASM_SHA256}; "
            "if intentionally rebuilt via `npm --prefix tantra-ui-web run wasm:build`, "
            "update PINNED_WASM_SHA256 in scripts/check_wasm_drift.py"
        )

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print(f"OK: tantra-ui-web WASM artifacts match ({wasm_hash[:12]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
