# 0026 — Licensing: no LICENSE files, mixed declared licences, third-party attribution

**Status**: open
**Filed**: 2026-11-23 — workspace design review (root plan 0021) · **Kind**: deployment · **Severity**: medium
**Plan**: [0023](../plans/0023-build-ci-release-engineering.md)

## What's stubbed or hardcoded

This is a non-commercial project. Non-commercial third-party licences are acceptable with attribution (decision
2026-11-20); the goal here is accurate, consistent labelling and proper attribution, not a commercial gate.

- Remaining repos outside root, `tantra-data`, `tantra-adapters`, `tantra-docs`, and `tantra-strategies` still lack committed `LICENSE`/`THIRD_PARTY_NOTICES.md` files and aligned `Cargo.toml`/`package.json` metadata.
- Declared licences remain to be reconciled across Rust/FFI (`AGPL-3.0-or-later`) vs MIT-declared Python adapters/SDK packages that import the wheel (`tantra-adapters`, `tantra-examples`).
- CI dependency licence scanning (`cargo-deny`, `pip-licenses`, `license-checker`) is not yet wired across workflows.

| Repo tracker / evidence | Severity | What it covers |
|---|---|---|
| ~~[strategies 0014](../../tantra-strategies/docs/gaps/README.md#closed-gaps)~~ *(closed 2026-12-06, `bda1ef0`)* | ~~medium~~ | Added required `license_spdx`, `attribution`, `commercial_use` fields + `LICENSE`/`NOTICE`/`THIRD_PARTY_NOTICES.md` |
| `tantra-ffi/pyproject.toml` | n/a | AGPL-3.0 declaration |
| `tantra-adapters/pyproject.toml:11` | n/a | MIT declaration alongside AGPL dependency |

## Why
- **Wave 1/2 root/Python/docs progress (2026-12-06, Agent B)**: Published ADR [0009](../design/0009-licensing-and-attribution.md), root `LICENSE` (`AGPL-3.0-or-later`), `NOTICE`, `THIRD_PARTY_NOTICES.md`, `deny.toml`, and per-repo `LICENSE` + `THIRD_PARTY_NOTICES.md` in `tantra-data` (`MIT`), `tantra-adapters` (`MIT`), `tantra-docs` (`CC-BY-4.0`), and `tantra-strategies` (`0014` closed: `LICENSE`/`NOTICE`/`THIRD_PARTY_NOTICES.md` + manifest provenance schema). Remaining Rust/examples/ui-web `LICENSE` files and CI `cargo-deny`/`pip-licenses`/`license-checker` wiring remain.


- Without a LICENSE file, others have no stated permission even for the intended non-commercial use.
- An MIT-labelled package that imports an AGPL extension is misleading about its effective terms when distributed.
- Share-alike and non-commercial components need clear attribution and labelling so users can see what applies to
  which part.

## How to close it

1. ADR [0009](../design/0009-licensing-and-attribution.md) published ✅ (`a1fc6dc`); finish reconciling `MIT` vs `AGPL-3.0-or-later` labels for packages importing the wheel.
2. Add `LICENSE` and SPDX `license-files` / headers to the remaining repos (`tantra-examples`, `tantra-ui-web`, and the 9 Rust workspaces); align `pyproject.toml`, `Cargo.toml` and `package.json` licence fields.
3. Add `THIRD_PARTY_NOTICES.md` per remaining repo (`root`, `data`, `adapters`, `docs`, `strategies` done ✅).
4. ~~`tantra-strategies`: make provenance and licence required library manifest fields (strategies 0014)~~ — **Done 2026-12-06 (`bda1ef0`)**.
5. CI: `cargo-deny` licence allow-list, `pip-licenses`, `license-checker` (npm), publishing the report as an artifact.

**Verification**: CI fails when a dependency licence is outside the allow-list or when a repo lacks LICENSE;
manifest schema test rejects library entries without provenance.

## Related

- Plan [0023](../plans/0023-build-ci-release-engineering.md) (licensing and SBOM); [0016](0016-indicator-golden-parity-suite.md)
  (indicator provenance).
