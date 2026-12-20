#!/usr/bin/env python3
"""Verify workspace LICENSE/NOTICE/THIRD_PARTY_NOTICES files and Python package licenses (ADR 0009)."""

from __future__ import annotations

import argparse
import importlib.metadata as md
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SUBMODULE_LICENSING_REPOS: tuple[tuple[str, tuple[str, ...]], ...] = (
    (".", ("LICENSE", "NOTICE", "THIRD_PARTY_NOTICES.md")),
    ("tantra-data", ("LICENSE", "THIRD_PARTY_NOTICES.md")),
    ("tantra-adapters", ("LICENSE", "THIRD_PARTY_NOTICES.md")),
    ("tantra-strategies", ("LICENSE", "NOTICE", "THIRD_PARTY_NOTICES.md")),
    ("tantra-examples", ("LICENSE", "THIRD_PARTY_NOTICES.md")),
    ("tantra-docs", ("LICENSE", "THIRD_PARTY_NOTICES.md")),
)

OPTIONAL_PRESENT_REPOS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("tantra-ui-web", ("LICENSE", "THIRD_PARTY_NOTICES.md")),
)

RUST_REPOS: tuple[str, ...] = (
    "tantra-core",
    "tantra-risk",
    "tantra-ledger",
    "tantra-market",
    "tantra-exec",
    "tantra-agent",
    "tantra-runtime",
    "tantra-ffi",
    "tantra-ui",
)

ALLOWED_TOKENS: frozenset[str] = frozenset(
    {
        "0BSD",
        "AGPL-3.0",
        "AGPL-3.0-or-later",
        "Apache-2.0",
        "BSD",
        "BSD-2-Clause",
        "BSD-3-Clause",
        "CC0-1.0",
        "CNRI-Python",
        "ISC",
        "MIT",
        "MIT-0",
        "MPL-2.0",
        "PSF-2.0",
        "Zlib",
    }
)

CLASSIFIER_TO_SPDX: dict[str, str] = {
    "License :: OSI Approved :: MIT License": "MIT",
    "License :: OSI Approved :: BSD License": "BSD",
    "License :: OSI Approved :: Apache Software License": "Apache-2.0",
    "License :: OSI Approved :: ISC License (ISCL)": "ISC",
    "License :: OSI Approved :: Mozilla Public License 2.0 (MPL 2.0)": "MPL-2.0",
    "License :: OSI Approved :: Python Software Foundation License": "PSF-2.0",
    "License :: OSI Approved :: GNU Affero General Public License v3": "AGPL-3.0",
    "License :: OSI Approved :: GNU Affero General Public License v3 or later (AGPLv3+)": "AGPL-3.0-or-later",
}

LEGACY_TO_SPDX: dict[str, str] = {
    "MIT": "MIT",
    "MIT License": "MIT",
    "MIT-0": "MIT-0",
    "BSD": "BSD",
    "BSD License": "BSD",
    "BSD-2-Clause": "BSD-2-Clause",
    "BSD-3-Clause": "BSD-3-Clause",
    "3-Clause BSD License": "BSD-3-Clause",
    "Apache-2.0": "Apache-2.0",
    "Apache 2.0": "Apache-2.0",
    "Apache Software License": "Apache-2.0",
    "ISC": "ISC",
    "MPL-2.0": "MPL-2.0",
    "PSF-2.0": "PSF-2.0",
    "AGPL-3.0": "AGPL-3.0",
    "AGPL-3.0-or-later": "AGPL-3.0-or-later",
    "MIT OR Apache-2.0": "MIT OR Apache-2.0",
}


def _tokens_allowed(expr: str) -> bool:
    parts = [
        p.strip("() ") for p in re.split(r"\b(?:AND|OR)\b", expr) if p.strip("() ")
    ]
    return bool(parts) and all(part in ALLOWED_TOKENS for part in parts)


def _infer_license_from_dist(dist: md.Distribution) -> str:
    meta = dist.metadata
    expr = (meta.get("License-Expression") or "").strip()
    if expr:
        return expr

    raw_lic = (meta.get("License") or "").strip()
    first_line = raw_lic.splitlines()[0].strip() if raw_lic else ""
    if first_line in LEGACY_TO_SPDX:
        return LEGACY_TO_SPDX[first_line]

    cls_tokens = [
        CLASSIFIER_TO_SPDX[c]
        for c in meta.get_all("Classifier", [])
        if c in CLASSIFIER_TO_SPDX
    ]
    if cls_tokens:
        return " OR ".join(dict.fromkeys(cls_tokens))

    if "Permission is hereby granted, free of charge" in raw_lic:
        return "MIT"

    for rel in meta.get_all("License-File", []):
        for file_path in dist.files or ():
            if file_path.name == Path(rel).name or str(file_path).endswith(rel):
                try:
                    text = file_path.read_text(encoding="utf-8")
                except (OSError, UnicodeDecodeError):
                    continue
                if "Permission is hereby granted, free of charge" in text:
                    return "MIT"
                if "Redistribution and use in source and binary forms" in text:
                    return "BSD-3-Clause"
                if "Apache License" in text and "Version 2.0" in text:
                    return "Apache-2.0"
    return first_line or "UNKNOWN"


def check_docs(include_rust: bool) -> list[str]:
    errors: list[str] = []
    for repo, required in SUBMODULE_LICENSING_REPOS:
        repo_dir = ROOT if repo == "." else ROOT / repo
        if not repo_dir.exists():
            errors.append(f"Missing expected workspace directory: {repo}")
            continue
        for filename in required:
            if not (repo_dir / filename).is_file():
                errors.append(f"Missing licensing file: {repo}/{filename}")
    for repo, required in OPTIONAL_PRESENT_REPOS:
        repo_dir = ROOT / repo
        if repo_dir.exists():
            for filename in required:
                if not (repo_dir / filename).is_file():
                    errors.append(f"Missing licensing file: {repo}/{filename}")
    if include_rust:
        for repo in RUST_REPOS:
            repo_dir = ROOT / repo
            if not (repo_dir / "LICENSE").is_file():
                errors.append(f"Missing Rust repo LICENSE: {repo}/LICENSE")
            if not (repo_dir / "THIRD_PARTY_NOTICES.md").is_file():
                errors.append(
                    f"Missing Rust repo THIRD_PARTY_NOTICES.md: {repo}/THIRD_PARTY_NOTICES.md"
                )
    return errors


def check_python() -> tuple[int, list[str]]:
    checked = 0
    errors: list[str] = []
    for dist in sorted(
        md.distributions(), key=lambda d: (d.metadata.get("Name") or "").lower()
    ):
        name = dist.metadata.get("Name") or "<unknown>"
        lic = _infer_license_from_dist(dist)
        checked += 1
        if not _tokens_allowed(lic):
            errors.append(
                f"{name} ({dist.version}): disallowed or unknown license {lic!r}"
            )
    return checked, errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check-docs",
        action="store_true",
        help="Verify LICENSE / NOTICE / THIRD_PARTY_NOTICES.md files exist.",
    )
    parser.add_argument(
        "--all-repos",
        action="store_true",
        help="With --check-docs, also require LICENSE / THIRD_PARTY_NOTICES.md in Rust repos.",
    )
    parser.add_argument(
        "--check-python",
        action="store_true",
        help="Verify all installed Python package licenses against the ADR 0009 allow-list.",
    )
    args = parser.parse_args(argv)
    if not args.check_docs and not args.check_python:
        args.check_docs = True
        args.check_python = True

    errors: list[str] = []
    if args.check_docs:
        doc_errors = check_docs(include_rust=args.all_repos)
        errors.extend(doc_errors)
        if not doc_errors:
            scope = "all repos" if args.all_repos else "root + Python/Web/Docs repos"
            print(f"check-licenses: licensing docs OK ({scope})")

    if args.check_python:
        count, py_errors = check_python()
        errors.extend(py_errors)
        if not py_errors:
            print(
                f"check-licenses: Python packages OK ({count} distributions verified)"
            )

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
