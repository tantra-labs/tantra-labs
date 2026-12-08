import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_fitness as cf

TIERS = {
    "repos": {
        "tantra-core": 0,
        "tantra-risk": 1,
        "tantra-market": 2,
        "tantra-agent": 3,
        "tantra-runtime": 3,
    },
    "crates": {"tantra-market-compute": 1},
}


def pkg(tmp_path, name, repo, deps=(), src=None):
    repo_dir = tmp_path / repo
    src_dir = repo_dir / "crates" / name / "src"
    src_dir.mkdir(parents=True, exist_ok=True)
    for rel, text in (src or {}).items():
        (src_dir / rel).write_text(text)
    ds = []
    for d in deps:
        if isinstance(d, str):
            d = (d, None, False)
        ds.append(cf.Dep(*d))
    return cf.Package(name, repo, src_dir, repo_dir, ds)


def graph(*pkgs):
    return {p.name: p for p in pkgs}


def keys(vs):
    return {v.key for v in vs}


def test_a1_upward(tmp_path):
    g = graph(
        pkg(tmp_path, "tantra-core", "tantra-core", ["tantra-agent-x"]),
        pkg(tmp_path, "tantra-agent-x", "tantra-agent"),
    )
    assert "up:tantra-core->tantra-agent-x" in keys(cf.check_a1(g, TIERS))


def test_a1_lateral_cross_repo_vs_same_repo(tmp_path):
    g = graph(
        pkg(
            tmp_path,
            "tantra-risk",
            "tantra-risk",
            ["tantra-runtime-a", "tantra-agent-a"],
        ),
        pkg(
            tmp_path,
            "tantra-agent-a",
            "tantra-agent",
            ["tantra-agent-b", "tantra-runtime-a"],
        ),
        pkg(tmp_path, "tantra-agent-b", "tantra-agent"),
        pkg(tmp_path, "tantra-runtime-a", "tantra-runtime"),
    )
    ks = keys(cf.check_a1(g, TIERS))
    assert "lateral:tantra-agent-a->tantra-runtime-a" in ks
    assert "lateral:tantra-agent-a->tantra-agent-b" not in ks


def test_a1_cycle(tmp_path):
    g = graph(
        pkg(tmp_path, "tantra-agent-a", "tantra-agent", ["tantra-agent-b"]),
        pkg(tmp_path, "tantra-agent-b", "tantra-agent", ["tantra-agent-a"]),
    )
    assert "cycle:tantra-agent-a,tantra-agent-b" in keys(cf.check_a1(g, TIERS))


def test_a2_dep_and_clock(tmp_path):
    p = pkg(
        tmp_path,
        "tantra-core",
        "tantra-core",
        ["tokio"],
        {"lib.rs": "fn f(){ Utc::now(); }\n// Utc::now(\n"},
    )
    ks = keys(cf.check_a2(graph(p)))
    assert "dep:tantra-core:tokio" in ks
    v = [x for x in cf.check_a2(graph(p)) if x.key.endswith("Utc::now")]
    assert v and v[0].count == 1


def test_a2_optional_dep_ok(tmp_path):
    p = pkg(tmp_path, "tantra-core", "tantra-core", [("tokio", None, True)])
    assert not cf.check_a2(graph(p))


def test_a3_axum(tmp_path):
    bad = pkg(
        tmp_path,
        "tantra-market-feeds",
        "tantra-market",
        ["axum", "tantra-ledger", "tantra-agent-core"],
    )
    ks = keys(cf.check_a3(graph(bad)))
    assert {
        "dep:tantra-market-feeds:axum",
        "dep:tantra-market-feeds:tantra-ledger",
        "dep:tantra-market-feeds:tantra-agent-core",
    } <= ks
    ok = pkg(tmp_path, "tantra-market-feeds", "tantra-market", [("axum", None, True)])
    assert not cf.check_a3(graph(ok))


def test_a4(tmp_path):
    p = pkg(
        tmp_path,
        "tantra-ffi-py",
        "tantra-ffi",
        ["axum", "tower", "tantra-runtime-server", ("axum", "dev", False)],
    )
    assert len(cf.check_a4(graph(p))) == 3


def test_a5_rules(tmp_path):
    g = graph(
        pkg(
            tmp_path,
            "tantra-agent-a",
            "tantra-agent",
            ["tantra-runtime-x", "tantra-ledger"],
        ),
        pkg(tmp_path, "tantra-agent-tools", "tantra-agent", ["tokio"]),
        pkg(tmp_path, "tantra-agent-chat-tools", "tantra-agent", ["tantra-ledger"]),
    )
    ks = keys(cf.check_a5(g))
    assert "R1:tantra-agent-a->tantra-runtime-x" in ks
    assert "R4:tantra-agent-a->tantra-ledger" in ks
    assert "R3:tantra-agent-tools->tokio" in ks
    assert not any("chat-tools" in k for k in ks)


def test_a6_hygiene(tmp_path):
    src = {
        "lib.rs": "#[test]\nfn t(){ let (a,b)=mpsc::unbounded_channel(); let x: f64 = 1.0; }\n// f32\n"
    }
    p = pkg(tmp_path, "tantra-risk", "tantra-risk", src=src)
    ks = keys(cf.check_a6(graph(p)))
    assert any(k.endswith(":test") for k in ks)
    assert any(k.endswith("unbounded_channel") for k in ks)
    assert any(k.endswith("f32/f64") for k in ks)


def test_a6_float_only_in_money_crates(tmp_path):
    p = pkg(
        tmp_path,
        "tantra-agent-a",
        "tantra-agent",
        src={"lib.rs": "let x: f64 = 1.0;\n"},
    )
    assert not cf.check_a6(graph(p))


def V(key="up:a->b", gate="A1", count=None):
    return cf.Violation(gate, key, "m", count)


def E(**kw):
    e = {"gate": "A1", "key": "up:a->b", "reason": "legacy", "phase": "Phase 2"}
    e.update(kw)
    return e


def test_allowlist_suppresses():
    rem, stale, _ = cf.apply_allowlist([V()], [E()])
    assert not rem and not stale


def test_stale_entry():
    rem, stale, _ = cf.apply_allowlist([], [E()])
    assert not rem and len(stale) == 1


def test_stale_makes_main_fail(tmp_path):
    al = tmp_path / "a.toml"
    al.write_text('[[allow]]\ngate="A1"\nkey="x"\nreason="r"\nphase="Phase 1"\n')
    tiers = tmp_path / "t.toml"
    tiers.write_text("[repos]\n")
    rc = cf.main(
        ["--root", str(tmp_path), "--allowlist", str(al), "--tiers", str(tiers)],
        metadata_runner=lambda m: {"packages": []},
    )
    assert rc == 1


@pytest.mark.parametrize(
    "body",
    [
        'gate="A1"\nkey="x"\nreason=""\nphase="Phase 1"\n',
        'gate="A1"\nkey="x"\nphase="Phase 1"\n',
        'gate="A1"\nkey="x"\nreason="r"\nphase="Phase ?"\n',
        'gate="A1"\nkey="x"\nreason="r"\nphase="Phase 6"\n',
    ],
)
def test_bad_allowlist_rejected(tmp_path, body):
    al = tmp_path / "a.toml"
    al.write_text("[[allow]]\n" + body)
    with pytest.raises(cf.ConfigError):
        cf.load_allowlist(al)


def test_ratchet():
    key = "c:src/a.rs:f32/f64"
    ent = [E(gate="A6", key=key, max_count=3)]
    rem, _, notes = cf.apply_allowlist([V(key, "A6", 3)], ent)
    assert not rem and not notes
    rem, _, _ = cf.apply_allowlist([V(key, "A6", 4)], ent)
    assert len(rem) == 1
    rem, _, notes = cf.apply_allowlist([V(key, "A6", 2)], ent)
    assert not rem and notes


def test_load_workspaces_canned(tmp_path):
    (tmp_path / "tantra-core").mkdir()
    (tmp_path / "tantra-core" / "Cargo.toml").write_text("")
    meta = {
        "packages": [
            {
                "name": "tantra-core",
                "manifest_path": str(tmp_path / "tantra-core" / "Cargo.toml"),
                "dependencies": [
                    {"name": "serde", "kind": None, "optional": False},
                    {"name": "tantra-x", "kind": "dev"},
                ],
            }
        ]
    }
    g = cf.load_workspaces(tmp_path, TIERS, lambda m: meta)
    assert list(g) == ["tantra-core"]
    assert [d.name for d in g["tantra-core"].normal_deps()] == ["serde"]
