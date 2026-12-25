#!/usr/bin/env python3
"""Fail when code uses a TANTRA_* name missing from the central registry (root gap 0028).

Registry: tantra-core/docs/config-reference.md (generated from tantra_core::settings).
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "tantra-core" / "docs" / "config-reference.md"
# Identifiers that look like settings but are not environment variables.
ALLOWLIST = {
    "TANTRA_AVAILABLE",  # Python constant: is the `tantra` wheel importable (tantra-data, tantra-examples)
    "TANTRA_TOOL_RESULT",  # prompt delimiter marker (tantra-agent-core prompt/render.rs)
    "TANTRA_THEMES",  # TypeScript constant: theme list (tantra-ui-web lib/themes.ts)
    "TANTRA_PYTHON_SDK_COMPLETIONS",  # TypeScript constant: editor completions (tantra-ui-web)
}
NAME_RE = re.compile(r"\bTANTRA_[A-Z0-9_]*[A-Z0-9]\b")
SKIP_DIRS = {"target", ".venv", "node_modules", ".next"}
SKIP_NAMES = {"Cargo.lock", "package-lock.json", "uv.lock", "poetry.lock", "yarn.lock", "pnpm-lock.yaml"}


def load_registry():
    exact, patterns, brokers = set(), [], []
    lines = REGISTRY.read_text(encoding="utf-8").splitlines()
    for line in lines:
        if line.startswith("- Brokers matching `{BROKER}`:"):
            brokers = re.findall(r"`([A-Z0-9]+)`", line.split(":", 1)[1])
    if not brokers:
        sys.exit(f"{REGISTRY}: no 'Brokers matching' line")
    for line in lines:
        m = re.match(r"\|\s*`(TANTRA_[^`]+)`\s*\|", line)
        if not m:
            continue
        name = m.group(1)
        if "{" in name:
            rx = name.replace("{BROKER}", "(?:" + "|".join(brokers) + ")").replace("{FIELD}", "[A-Z0-9_]+")
            patterns.append((re.compile(rf"^{rx}(?:_FILE)?$")))
        else:
            exact.add(name)
    return exact, patterns


def tracked_files(repo):
    out = subprocess.run(["git", "-C", str(repo), "ls-files", "-z"],
                         capture_output=True, check=True).stdout.decode("utf-8", "replace")
    for rel in filter(None, out.split("\0")):
        p = Path(rel)
        if SKIP_DIRS & set(p.parts) or p.suffix == ".md" or p.name in SKIP_NAMES or p.suffix == ".lock":
            continue
        f = repo / rel
        if f.is_file():
            yield f


def main():
    exact, patterns = load_registry()
    repos = sorted(d for d in ROOT.glob("tantra-*") if (d / ".git").exists())
    # The root repo's own tracked files (.github/, Makefile, scripts/, ...); submodules are
    # gitlinks there, which `tracked_files` skips because they are directories.
    files = [f for r in [ROOT, *repos] for f in tracked_files(r)]
    bad = []
    for f in files:
        if not f.is_file() or SKIP_DIRS & set(f.parts) or f.suffix in {".md", ".lock"}:
            continue
        try:
            text = f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for i, line in enumerate(text.splitlines(), 1):
            for name in NAME_RE.findall(line):
                if name in exact or name in ALLOWLIST or any(p.match(name) for p in patterns):
                    continue
                bad.append(f"{f.relative_to(ROOT)}:{i}:{name}")
    if bad:
        print("Unregistered TANTRA_* names (add to tantra-core/src/settings.rs):")
        print("\n".join(bad))
        return 1
    print(f"OK: {len(exact) + len(patterns)} names registered")
    return 0


if __name__ == "__main__":
    sys.exit(main())
