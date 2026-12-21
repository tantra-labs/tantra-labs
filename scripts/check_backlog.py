#!/usr/bin/env python3
"""Compare open gap and plan documents with the backlog plan and the index files.

Fails when an open document is missing from docs/plans/0027-backlog-burn-down.md, when that plan
schedules a document that is not open, or when an index and its folder disagree.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "docs/plans/0027-backlog-burn-down.md"
REPOS = "core risk ledger market exec agent runtime ffi ui ui-web strategies adapters data examples docs"
NAMES = "|".join(sorted(["root", *REPOS.split()], key=len, reverse=True))
# "runtime 0059", "root plans 0001, 0005", "runtime 0012 and 0013"
REF = re.compile(rf"\b({NAMES})\s+(plans?\s+)?(\d{{4}}(?:(?:, | and )\d{{4}})*)")


def docs_dir(repo: str, kind: str) -> Path:
    return (ROOT if repo == "root" else ROOT / f"tantra-{repo}") / "docs" / kind


def open_docs() -> set[tuple[str, str, str]]:
    return {
        (repo, kind, path.name[:4])
        for repo in ["root", *REPOS.split()]
        for kind in ("gaps", "plans")
        for path in docs_dir(repo, kind).glob("[0-9][0-9][0-9][0-9]-*.md")
    } - {("root", "plans", PLAN.name[:4])}


def scheduled(text: str) -> set[tuple[str, str, str]]:
    found = set()
    for line in text.splitlines():
        plans_row = "design-review plans:" in line
        for repo, plan, numbers in REF.findall(line):
            kind = "plans" if plan or plans_row else "gaps"
            found |= {(repo, kind, n) for n in re.findall(r"\d{4}", numbers)}
    return found


def index_errors() -> list[str]:
    errors = []
    for repo in ["root", *REPOS.split()]:
        for kind in ("gaps", "plans"):
            folder = docs_dir(repo, kind)
            index = folder / "README.md"
            if not index.exists():
                continue
            text = index.read_text(encoding="utf-8")
            linked = set(re.findall(r"\]\((\d{4}-[^)#]+\.md)", text))
            present = {p.name for p in folder.glob("[0-9][0-9][0-9][0-9]-*.md")}
            errors += [
                f"{repo} {kind}: index links to missing {n}"
                for n in sorted(linked - present)
            ]
            errors += [
                f"{repo} {kind}: {n} is not in the index"
                for n in sorted(present - linked)
            ]
    return errors


def main() -> int:
    body = PLAN.read_text(encoding="utf-8")
    is_open = open_docs()
    active = body[body.index("\n## 2.") : body.index("\n## 5.")]
    listed = scheduled(active)
    errors = [f"not in the plan: {' '.join(d)}" for d in sorted(is_open - listed)]
    errors += [
        f"in the plan but not open: {' '.join(d)}" for d in sorted(listed - is_open)
    ]
    errors += index_errors()
    print("\n".join(errors) or f"OK: {len(is_open)} open documents, all scheduled")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
