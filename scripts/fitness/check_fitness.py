#!/usr/bin/env python3
"""Workspace Architectural Fitness harness (plan 0026 section 6, gates A1-A6)."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tomllib
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
GATES = ["A1", "A2", "A3", "A4", "A5", "A6"]
PHASE_RE = re.compile(r"^Phase [1-5]$")

PURE_CRATES = [
    "tantra-core",
    "tantra-risk",
    "tantra-ledger",
    "tantra-market-compute",
    "tantra-exec-paper",
    "tantra-agent-core",
    "tantra-ui-core",
]
MONEY_CRATES = [
    "tantra-core",
    "tantra-risk",
    "tantra-ledger",
    "tantra-market-compute",
    "tantra-exec-paper",
]
A2_FORBIDDEN_DEPS = [
    "tokio",
    "reqwest",
    "sqlx",
    "axum",
    "tokio-tungstenite",
    "hyper",
    "tower",
]
A2_PATTERNS = {
    "Utc::now": re.compile(r"Utc::now\("),
    "SystemTime::now": re.compile(r"SystemTime::now\("),
    "Instant::now": re.compile(r"Instant::now\("),
    "std::fs": re.compile(r"std::fs::"),
    "tokio": re.compile(r"tokio::"),
}
CONNECTOR_CRATES = [
    "tantra-market-feeds",
    "tantra-exec-brokers",
    "tantra-market-zerodha",
    "tantra-market-dhan",
    "tantra-exec-zerodha",
    "tantra-exec-upstox",
    "tantra-exec-angelone",
]
A4_CRATES = ["tantra-ffi-py", "tantra-runtime-engine", "tantra-runtime-api"]
A4_FORBIDDEN = ["axum", "tower", "tantra-runtime-server"]
R3_FORBIDDEN = ["tokio", "async-trait", "reqwest", "sqlx"]
A6_PATTERNS = {
    "cfg(test)": re.compile(r"#\[cfg\(test\)\]"),
    "test": re.compile(r"#\[test\]"),
    "unbounded_channel": re.compile(r"unbounded_channel"),
}
F_RE = re.compile(r"\bf(32|64)\b")


@dataclass
class Dep:
    name: str
    kind: str | None = None
    optional: bool = False


@dataclass
class Package:
    name: str
    repo: str
    src_dir: Path
    repo_dir: Path
    deps: list[Dep] = field(default_factory=list)

    def normal_deps(self) -> list[Dep]:
        return [d for d in self.deps if d.kind is None]


@dataclass
class Violation:
    gate: str
    key: str
    message: str
    count: int | None = None  # set for count-based source-scan violations


class ConfigError(Exception):
    pass


def cargo_metadata_runner(manifest: Path) -> dict:
    out = subprocess.check_output(
        [
            "cargo",
            "metadata",
            "--no-deps",
            "--format-version",
            "1",
            "--manifest-path",
            str(manifest),
        ],
        stderr=subprocess.DEVNULL,
    )
    return json.loads(out)


def load_tiers(path: Path) -> dict:
    with open(path, "rb") as f:
        data = tomllib.load(f)
    return {"repos": data.get("repos", {}), "crates": data.get("crates", {})}


def load_workspaces(
    root: Path, tiers: dict, metadata_runner=cargo_metadata_runner
) -> dict[str, Package]:
    graph: dict[str, Package] = {}
    for repo in tiers["repos"]:
        manifest = root / repo / "Cargo.toml"
        if not manifest.is_file():
            continue
        meta = metadata_runner(manifest)
        for p in meta["packages"]:
            mdir = Path(p["manifest_path"]).parent
            deps = [
                Dep(d["name"], d.get("kind"), bool(d.get("optional")))
                for d in p.get("dependencies", [])
                if d["name"].startswith("tantra-") or d.get("kind") is None
            ]
            graph[p["name"]] = Package(p["name"], repo, mdir / "src", root / repo, deps)
    return graph


def tier_of(graph: dict[str, Package], tiers: dict, name: str) -> int:
    if name in tiers["crates"]:
        return tiers["crates"][name]
    return tiers["repos"][graph[name].repo]


def internal_edges(graph: dict[str, Package]):
    for pkg in graph.values():
        for d in pkg.normal_deps():
            if d.name.startswith("tantra-") and d.name in graph and d.name != pkg.name:
                yield pkg, graph[d.name]


def _sccs(nodes, adj):
    index, low, on, stack, out = {}, {}, set(), [], []
    counter = [0]

    def visit(v):
        index[v] = low[v] = counter[0]
        counter[0] += 1
        stack.append(v)
        on.add(v)
        for w in adj[v]:
            if w not in index:
                visit(w)
                low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop()
                on.discard(w)
                comp.append(w)
                if w == v:
                    break
            out.append(comp)

    for n in nodes:
        if n not in index:
            visit(n)
    return out


def check_a1(graph, tiers) -> list[Violation]:
    vs = []
    adj = defaultdict(list)
    for src, dep in internal_edges(graph):
        adj[src.name].append(dep.name)
        ts, td = tier_of(graph, tiers, src.name), tier_of(graph, tiers, dep.name)
        edge = f"{src.name}->{dep.name}"
        if td > ts:
            vs.append(
                Violation("A1", f"up:{edge}", f"upward edge {edge} (L{ts} -> L{td})")
            )
        elif td == ts and src.repo != dep.repo:
            vs.append(
                Violation(
                    "A1",
                    f"lateral:{edge}",
                    f"lateral cross-repo edge {edge} (both L{ts})",
                )
            )
    for comp in _sccs(sorted(graph), adj):
        if len(comp) > 1:
            names = sorted(comp)
            vs.append(
                Violation(
                    "A1", "cycle:" + ",".join(names), f"dependency cycle among {names}"
                )
            )
    return vs


def iter_src_lines(pkg: Package):
    if not pkg.src_dir.is_dir():
        return
    for f in sorted(pkg.src_dir.rglob("*.rs")):
        if "target" in f.relative_to(pkg.repo_dir).parts:
            continue
        rel = f.relative_to(pkg.repo_dir).as_posix()
        for line in f.read_text(errors="replace").splitlines():
            if line.strip().startswith("//"):
                continue
            yield rel, line


def scan(pkg: Package, patterns: dict, gate: str) -> list[Violation]:
    counts: dict[tuple[str, str], int] = defaultdict(int)
    for rel, line in iter_src_lines(pkg):
        for pname, rx in patterns.items():
            n = len(rx.findall(line))
            if n:
                counts[(rel, pname)] += n
    return [
        Violation(
            gate,
            f"{pkg.name}:{rel}:{pname}",
            f"{pkg.name}: {rel} has {n} x `{pname}`",
            n,
        )
        for (rel, pname), n in sorted(counts.items())
    ]


def _dep_violations(gate, pkg, forbidden, why="") -> list[Violation]:
    vs = []
    for d in pkg.normal_deps():
        if d.name in forbidden or any(
            f.endswith("*") and d.name.startswith(f[:-1]) for f in forbidden
        ):
            vs.append(
                Violation(
                    gate,
                    f"dep:{pkg.name}:{d.name}",
                    f"{pkg.name} depends on {d.name}{why}",
                )
            )
    return vs


def check_a2(graph, tiers=None) -> list[Violation]:
    vs = []
    for name in PURE_CRATES:
        pkg = graph.get(name)
        if not pkg:
            continue
        for d in pkg.normal_deps():
            if d.name in A2_FORBIDDEN_DEPS and not d.optional:
                vs.append(
                    Violation(
                        "A2", f"dep:{name}:{d.name}", f"{name} depends on {d.name}"
                    )
                )
        vs += scan(pkg, A2_PATTERNS, "A2")
    return vs


def check_a3(graph, tiers=None) -> list[Violation]:
    vs = []
    for name in CONNECTOR_CRATES:
        pkg = graph.get(name)
        if not pkg:
            continue
        for d in pkg.normal_deps():
            bad = (
                d.name == "tantra-ledger"
                or d.name.startswith("tantra-runtime-")
                or d.name.startswith("tantra-agent-")
                or (d.name == "axum" and not d.optional)
            )
            if bad:
                vs.append(
                    Violation(
                        "A3",
                        f"dep:{name}:{d.name}",
                        f"connector {name} depends on {d.name}",
                    )
                )
    return vs


def check_a4(graph, tiers=None) -> list[Violation]:
    vs = []
    for name in A4_CRATES:
        if name in graph:
            vs += _dep_violations("A4", graph[name], A4_FORBIDDEN)
    return vs


def check_a5(graph, tiers=None) -> list[Violation]:
    vs = []
    for name, pkg in graph.items():
        if not name.startswith("tantra-agent-"):
            continue
        for d in pkg.normal_deps():
            if d.name.startswith(("tantra-runtime-", "tantra-exec-", "tantra-market-")):
                vs.append(
                    Violation(
                        "A5", f"R1:{name}->{d.name}", f"R1: {name} depends on {d.name}"
                    )
                )
            if name == "tantra-agent-tools" and d.name in R3_FORBIDDEN:
                vs.append(
                    Violation(
                        "A5", f"R3:{name}->{d.name}", f"R3: {name} depends on {d.name}"
                    )
                )
            if d.name == "tantra-ledger" and name != "tantra-agent-chat-tools":
                vs.append(
                    Violation(
                        "A5",
                        f"R4:{name}->{d.name}",
                        f"R4: {name} depends on tantra-ledger",
                    )
                )
    return vs


def check_a6(graph, tiers=None) -> list[Violation]:
    vs = []
    for name, pkg in sorted(graph.items()):
        vs += scan(pkg, A6_PATTERNS, "A6")
        if name in MONEY_CRATES:
            vs += scan(pkg, {"f32/f64": F_RE}, "A6")
    return vs


CHECKS = {
    "A1": check_a1,
    "A2": check_a2,
    "A3": check_a3,
    "A4": check_a4,
    "A5": check_a5,
    "A6": check_a6,
}


def run_all(graph, tiers) -> list[Violation]:
    out = []
    for g in GATES:
        out += CHECKS[g](graph, tiers)
    return out


def load_allowlist(path: Path | None) -> list[dict]:
    if path is None or not path.is_file():
        return []
    with open(path, "rb") as f:
        entries = tomllib.load(f).get("allow", [])
    for i, e in enumerate(entries):
        where = f"allowlist entry #{i + 1} ({e.get('gate')}/{e.get('key')})"
        if e.get("gate") not in GATES:
            raise ConfigError(f"{where}: invalid gate")
        if not e.get("key"):
            raise ConfigError(f"{where}: missing key")
        if not str(e.get("reason", "")).strip():
            raise ConfigError(f"{where}: missing reason")
        if not PHASE_RE.match(str(e.get("phase", ""))):
            raise ConfigError(
                f"{where}: phase must match '^Phase [1-5]$', got {e.get('phase')!r}"
            )
    return entries


def apply_allowlist(violations, entries):
    """Return (remaining violations, stale entries, ratchet notices)."""
    by_key = {(e["gate"], e["key"]): e for e in entries}
    seen = set()
    remaining, notices = [], []
    for v in violations:
        e = by_key.get((v.gate, v.key))
        if e is None:
            remaining.append(v)
            continue
        seen.add((v.gate, v.key))
        if v.count is not None:
            cap = e.get("max_count", 1)
            if v.count > cap:
                remaining.append(
                    Violation(
                        v.gate,
                        v.key,
                        f"{v.message} (exceeds allowlisted max_count={cap})",
                        v.count,
                    )
                )
            elif v.count < cap:
                notices.append(
                    f"ratchet down {v.gate} {v.key}: count {v.count} < max_count {cap}"
                )
    stale = [e for k, e in by_key.items() if k not in seen]
    return remaining, stale, notices


def write_baseline(violations, path: Path) -> None:
    lines = ["# Bootstrap baseline: hand-edit every reason/phase before use.\n"]
    for v in violations:
        lines.append("[[allow]]")
        lines.append(f'gate = "{v.gate}"')
        lines.append(f"key = {json.dumps(v.key)}")
        lines.append('reason = "TODO"')
        lines.append('phase = "Phase ?"')
        if v.count is not None:
            lines.append(f"max_count = {v.count}")
        lines.append("")
    path.write_text("\n".join(lines))


def main(argv=None, metadata_runner=cargo_metadata_runner) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--allowlist", default=str(HERE / "allowlist.toml"))
    ap.add_argument("--tiers", default=str(HERE / "tiers.toml"))
    ap.add_argument("--root", default=".")
    ap.add_argument("--write-baseline", action="store_true")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    tiers = load_tiers(Path(a.tiers))
    graph = load_workspaces(root, tiers, metadata_runner)
    violations = run_all(graph, tiers)
    if a.write_baseline:
        write_baseline(violations, Path(a.allowlist))
        print(
            f"wrote {len(violations)} baseline entries to {a.allowlist} (set reason/phase by hand)"
        )
        return 0
    try:
        entries = load_allowlist(Path(a.allowlist))
    except ConfigError as e:
        print(f"CONFIG ERROR: {e}")
        return 1
    remaining, stale, notices = apply_allowlist(violations, entries)
    for g in GATES:
        vs = [v for v in remaining if v.gate == g]
        total = sum(1 for v in violations if v.gate == g)
        print(f"{g}: {len(vs)} violation(s), {total - len(vs)} allowlisted")
        for v in vs:
            print(f"  VIOLATION [{v.key}] {v.message}")
    for e in stale:
        print(
            f"  STALE allowlist entry {e['gate']} {e['key']} (phase {e['phase']}): remove it"
        )
    for n in notices:
        print(f"  NOTICE {n}")
    ok = not remaining and not stale
    print(f"packages={len(graph)} -> {'OK' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
