# ADR 0009 — Outbound Licensing & Third-Party Attribution Policy

**Status**: Accepted (2026-12-06) · **Addresses**: Root [Gap 0026](../gaps/0026-licensing-files-and-attribution.md), [Plan 0023](../plans/0023-build-ci-release-engineering.md) Phase B4

## 1. Context

The Tantra Labs superproject spans 15 submodules across Rust platform engines, a PyO3/Arrow FFI wheel, pure-Python SDK/adapter/data/strategy packages, a Next.js web workbench, and MkDocs documentation. Previously, no repository shipped a `LICENSE`, `NOTICE`, or `THIRD_PARTY_NOTICES.md` file, and package manifests declared `AGPL-3.0` on Rust crates/`tantra-ffi` alongside `MIT` on Python packages that import `tantra`.

Tantra Labs is a **non-commercial** research and trading platform. The policy goal is accurate, transparent outbound labeling and faithful attribution.

## 2. Outbound License Policy by Artifact Class

| Artifact Class | Repositories | SPDX License | Notes |
|---|---|---|---|
| **Platform Core, Engines, Services & FFI Wheel** | Superproject root, `tantra-core`, `tantra-risk`, `tantra-ledger`, `tantra-market`, `tantra-exec`, `tantra-agent`, `tantra-runtime`, `tantra-ffi`, `tantra-ui` | `AGPL-3.0-or-later` | Copyleft applies across network/service boundaries (`tantra serve`, MCP/ACP) and combined `tantra` FFI distributions. |
| **Pure-Python SDK & Adapters (Standalone Source)** | `tantra-data`, `tantra-adapters`, `tantra-strategies`, `tantra-examples` | `MIT` (standalone) | Standalone pure-Python source is `MIT`; `NOTICE` & `THIRD_PARTY_NOTICES.md` explicitly note that combined distributions linking the `AGPL-3.0` `tantra` wheel are governed by `AGPL-3.0-or-later`, and indicator manifests carrying `CC-BY-NC-SA` provenance remain non-commercial. |
| **Web Workbench** | `tantra-ui-web` | `MIT` (or `AGPL-3.0-or-later` when bundled) | Client UI communicating solely over `/api/v2` HTTP/WS; bundled WASM (`tantra-ui-api-wasm`) remains `AGPL-3.0-or-later`. |
| **Documentation** | `tantra-docs` | `CC-BY-4.0` (code snippets `MIT`) | Technical manual and architecture docs. |

## 3. Non-Commercial Indicator Provenance

Indicator/strategy manifests in `tantra-strategies` derived from community `CC BY-NC-SA` algorithms must declare structured `provenance` (`author`, `source_url`) and `license` fields in their library manifest, enforced by schema tests (`tantra-strategies` gap `0014`).

## 4. CI Enforcement

- Rust dependencies are checked against root `deny.toml` (`cargo deny check`).
- Root CI checks for the presence of `LICENSE`, `NOTICE`, and `THIRD_PARTY_NOTICES.md`.
- Release workflows record exact submodule SHAs and lockfile SHA-256 digests (`dist/manifest/`).
