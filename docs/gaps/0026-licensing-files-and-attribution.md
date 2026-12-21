# 0026 — Licensing: no LICENSE files, mixed declared licences, third-party attribution

**Status**: open
**Filed**: 2026-11-23 — workspace design review (root plan 0021) · **Kind**: deployment · **Severity**: medium
**Plan**: [0023](../plans/0023-build-ci-release-engineering.md)
**Checked against the code 2026-12-21**: The Python and web repos have their licence files. Left: the Rust repos.

## What's stubbed or hardcoded

This is a non-commercial project. Non-commercial third-party licences are acceptable with attribution (decision
2026-11-20); the goal here is accurate, consistent labelling and proper attribution, not a commercial gate.

- The 9 Rust workspaces still lack committed per-repo `LICENSE` / `THIRD_PARTY_NOTICES.md` files and aligned `Cargo.toml` license metadata.
- CI dependency licence scanning for Rust (`cargo-deny` wired per-repo via `rust-repo-ci.yml`) awaits Rust repo CI wiring.

| Repo tracker / evidence | Severity | What it covers |
|---|---|---|
| ~~[strategies 0014](../../tantra-strategies/docs/gaps/README.md#closed-gaps)~~ *(closed 2026-12-06, `bda1ef0`)* | ~~medium~~ | Added required `license_spdx`, `attribution`, `commercial_use` fields + `LICENSE`/`NOTICE`/`THIRD_PARTY_NOTICES.md` |
| `tantra-ffi/pyproject.toml` | n/a | AGPL-3.0 declaration |
| `tantra-adapters/pyproject.toml:11` | n/a | MIT declaration alongside AGPL dependency (clarified in `THIRD_PARTY_NOTICES.md` and root `NOTICE`) |

## Why
- **Wave 1/2 root/Python/docs progress (2026-12-06, Agent B)**: Published ADR [0009](../design/0009-licensing-and-attribution.md), root `LICENSE` (`AGPL-3.0-or-later`), `NOTICE`, `THIRD_PARTY_NOTICES.md`, `deny.toml`, and per-repo `LICENSE` + `THIRD_PARTY_NOTICES.md` in `tantra-data` (`MIT`), `tantra-adapters` (`MIT`), `tantra-docs` (`CC-BY-4.0`), and `tantra-strategies` (`0014` closed: `LICENSE`/`NOTICE`/`THIRD_PARTY_NOTICES.md` + manifest provenance schema).
- **Wave 4 non-Rust licensing & CI audit completion (2026-12-20, Agent B)**: Added `LICENSE` (`MIT` + combined `AGPL-3.0-or-later` / `CC-BY-NC-SA-4.0` notice) and `THIRD_PARTY_NOTICES.md` to `tantra-examples` (`0fee827`) and `tantra-ui-web` (`4452a9e`, plus `package.json` `"license": "MIT"`, `README.md` ADR `0009` note, and `npm run check:licenses` auditing 433 `node_modules` packages in `tantra-ui-web/.github/workflows/ci.yml`). Added `scripts/check-licenses.py` (`--check-docs`, `--check-python`, `--all-repos` for Rust readiness) and wired it into root `.github/workflows/{ci,python-repo-ci,release}.yml`. Remaining work is Rust-repo `LICENSE`/`THIRD_PARTY_NOTICES.md` + `cargo-deny` per-repo CI (Agent A).

- Without a LICENSE file, others have no stated permission even for the intended non-commercial use.
- An MIT-labelled package that imports an AGPL extension is misleading about its effective terms when distributed.
- Share-alike and non-commercial components need clear attribution and labelling so users can see what applies to
  which part.

## How to close it

1. ADR [0009](../design/0009-licensing-and-attribution.md) published ✅ (`a1fc6dc`); finish reconciling `MIT` vs `AGPL-3.0-or-later` labels for packages importing the wheel.
2. Add `LICENSE` and SPDX `license-files` / headers to the 9 Rust workspaces (`root`, `data`, `adapters`, `docs`, `strategies`, `examples`, `ui-web` done ✅); align `Cargo.toml` licence fields (`pyproject.toml` / `package.json` done ✅).
3. Add `THIRD_PARTY_NOTICES.md` per Rust repo (`root`, `data`, `adapters`, `docs`, `strategies`, `examples`, `ui-web` done ✅).
4. ~~`tantra-strategies`: make provenance and licence required library manifest fields (strategies 0014)~~ — **Done 2026-12-06 (`bda1ef0`)**.
5. CI: `cargo-deny` licence allow-list across Rust repos; Python & npm allow-list audits (`scripts/check-licenses.py`, `tantra-ui-web` `npm run check:licenses`) wired in `.github/workflows/`.

**Verification**: CI fails when a dependency licence is outside the allow-list or when a repo lacks LICENSE;
manifest schema test rejects library entries without provenance.

## Related

- Plan [0023](../plans/0023-build-ci-release-engineering.md) (licensing and SBOM); 0016 (closed)
  (indicator provenance).
