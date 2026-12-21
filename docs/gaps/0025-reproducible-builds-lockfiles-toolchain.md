# 0025 — Reproducible builds: untracked lockfiles, no toolchain pin, no Python lockfiles

**Status**: open
**Filed**: 2026-11-23 — workspace design review (root plan 0021) · **Kind**: deployment · **Severity**: high
**Plan**: [0023](../plans/0023-build-ci-release-engineering.md)
**Checked against the code 2026-12-21**: Still true: `Cargo.lock` is ignored in every Rust repo except `tantra-ffi`.

## What's stubbed or hardcoded

- `Cargo.lock` is untracked in 8 of 9 Rust workspaces (agent, core, exec, ledger, market, risk, runtime, ui); only
  `tantra-ffi` tracks it. Each workspace resolves independently, so patch versions of tokio, axum, reqwest and
  rustls drift silently.
- `tantra-ffi/.cargo/config.toml:11` hardcodes `PYO3_PYTHON = "/usr/bin/python3"`.

| Repo tracker / evidence | Severity | What it covers |
|---|---|---|
| ~~[strategies 0017](../../tantra-strategies/docs/gaps/README.md#closed-gaps)~~ *(closed 2026-12-06, `bda1ef0`)* | ~~medium~~ | Added `tantra~=0.1.0` / `tantra-data~=0.1.0` pins, `constraints.txt`, and typed wheel host protocols |
| ~~`tantra-ui-web` `.nvmrc` / `engines`~~ *(landed 2026-12-07)* | ~~low~~ | Added `.nvmrc` (`22`), `package.json` `engines` (`>=22 <23`), and CI `node-version: 22` |
| `.gitignore` in each Rust repo | n/a | `Cargo.lock` ignored |
| `Makefile` (root) `prepare` | n/a | Unpinned tool install |

## Why
- **Wave 1–3 Agent B progress (2026-12-06/07)**: Added root `rust-toolchain.toml` (`1.97.1` + `wasm32-unknown-unknown`), `pyproject.toml` + `uv.lock` + `requirements-lock.txt`, `.pre-commit-config.yaml`, `mk/{python,rust}.mk`, pinned `ruff`/`mypy`/`pytest` + Python `3.11`/`3.12` CI matrices in `tantra-data`, `tantra-adapters`, and `tantra-strategies` (`0017` closed), and `tantra-ui-web` `.nvmrc` (`22`) + `engines` (`>=22 <23`).
- **Wave 4 build-discipline fix (2026-12-20, Agent B)**: Fixed `maturin` PEP 517 (`python-repo-ci.yml`) and `release.yml` wheel builds to pass `--profile prod` without the conflicting `--release` flag (`maturin` rejected `--release --profile prod`). Rust `Cargo.lock` tracking, per-Rust-repo `rust-toolchain.toml`, and `PYO3_PYTHON` removal in `tantra-ffi` remain for Agent A / Wave 4.

- `tantra-runtime`, `tantra-exec`, `tantra-ui` and `tantra-agent` produce deployed binaries; two builds a day
  apart can differ, a yanked crate cannot be audited, and a rollback cannot be rebuilt bit for bit.
- "Which code ran on date X" (audit evidence) is unanswerable without a lock and toolchain per release.
- Lint results differ per day when ruff/mypy float; Python lower bounds are never tested.

## How to close it

1. Each Rust repo: remove `Cargo.lock` from `.gitignore`, commit it; CI builds with `--locked`.
2. Add `rust-toolchain.toml` (pinned channel, rustfmt, clippy, wasm32 target) per repo (`root` done ✅) and read it in Rust CI.
3. Python: root `uv.lock` + `requirements-lock.txt` **done** (`a1fc6dc`); `ffi` 3.10/3.12/3.13 CI matrix + `uv sync --locked` enforcement in Wave 4/5.
4. ~~`tantra-ui-web`: add `engines`, `.nvmrc`, commit `package-lock.json` policy (`npm ci` only)~~ — **Done 2026-12-07** (`.nvmrc` `22`, `engines >=22 <23`, CI `npm ci`).
5. Root release record lists lockfile hashes and exact submodule SHAs (see plan 0023 release sketch).
6. Remove the hardcoded `PYO3_PYTHON` or override it in CI and document it.

**Verification**: CI fails if a lockfile is dirty after build; `cargo build --locked` and `uv sync --locked` are
required steps; a clean checkout builds twice to the same artifact hash on the same runner image.

## Related

- Root plan 0019 P1.7 aligns versions only (sha2, getrandom, tokio-tungstenite, proptest, bytes), not locks or toolchain.
- [0024](0024-no-ci-for-rust-repos.md), [0029](0029-generated-artifact-drift.md).
