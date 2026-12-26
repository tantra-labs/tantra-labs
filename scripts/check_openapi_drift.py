#!/usr/bin/env python3
"""Verify zero OpenAPI schema and client drift across all consumer repositories.

Checks:
1. Duplicate OpenAPI documents (`tantra-market/schema/openapi/openapi.json` and
   `tantra-ffi/schema/openapi.json`) remain deleted.
2. `tantra-runtime/scripts/gen_rust_client_ops.py --check`
3. `tantra-ffi/scripts/gen_client_models.py --check`
4. `tantra-agent/scripts/gen_runtime_ops.py --check`
5. `tantra-ui-web/scripts/codegen-api.mjs --check`
6. `tantra-docs/scripts/gen_api_reference.py --check`

Exit 0 when every check passes; exit 1 on any drift or duplicate copy.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FORBIDDEN_DUPLICATES = [
    ROOT / "tantra-market" / "schema" / "openapi" / "openapi.json",
    ROOT / "tantra-ffi" / "schema" / "openapi.json",
]

CHECKS: list[tuple[str, Path, list[str]]] = [
    (
        "tantra-runtime Rust client_ops.rs",
        ROOT / "tantra-runtime",
        ["python3", "scripts/gen_rust_client_ops.py", "--check"],
    ),
    (
        "tantra-ffi Python _models.py + _ops.py",
        ROOT / "tantra-ffi",
        ["python3", "scripts/gen_client_models.py", "--check"],
    ),
    (
        "tantra-agent MCP runtime_ops.rs",
        ROOT / "tantra-agent",
        ["python3", "scripts/gen_runtime_ops.py", "--check"],
    ),
    (
        "tantra-ui-web TS api-schema.d.ts",
        ROOT / "tantra-ui-web",
        ["node", "scripts/codegen-api.mjs", "--check"],
    ),
    (
        "tantra-docs openapi.v2.json + api-reference.md",
        ROOT / "tantra-docs",
        ["python3", "scripts/gen_api_reference.py", "--check"],
    ),
]


def main() -> int:
    failures: list[str] = []

    canonical = (
        ROOT
        / "tantra-runtime"
        / "crates"
        / "tantra-runtime-server"
        / "schema"
        / "openapi.v2.json"
    )
    if not canonical.is_file():
        print(f"FAIL: canonical OpenAPI spec missing: {canonical}", file=sys.stderr)
        return 1

    for dup in FORBIDDEN_DUPLICATES:
        if dup.exists():
            msg = f"duplicate OpenAPI file exists: {dup.relative_to(ROOT)}"
            print(f"FAIL: {msg}", file=sys.stderr)
            failures.append(msg)

    for label, cwd, cmd in CHECKS:
        if not cwd.is_dir():
            print(f"SKIP: {label} ({cwd.name} not checked out)")
            continue
        proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            print(f"FAIL: {label}", file=sys.stderr)
            if proc.stdout:
                print(proc.stdout.rstrip(), file=sys.stderr)
            if proc.stderr:
                print(proc.stderr.rstrip(), file=sys.stderr)
            failures.append(label)
        else:
            print(f"OK: {label}")

    if failures:
        print(f"\nOpenAPI drift check failed ({len(failures)}): {', '.join(failures)}", file=sys.stderr)
        return 1
    print("\nOK: canonical OpenAPI and all generated clients are in sync.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
