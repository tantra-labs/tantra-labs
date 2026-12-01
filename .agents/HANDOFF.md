# HANDOFF — tantra-labs

**Status**: Root Plan [`docs/plans/0024`](../docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md) **Phases 0–2 COMPLETE** across L0–L3 (`tantra-core` `0007`, `tantra-data` `0012`, `tantra-ledger` `0007`, `tantra-risk` `0004`, `tantra-market` `0007`+`0018`, `tantra-exec` `0005`, `tantra-agent` `0022`, `tantra-runtime` `0014`), **`tantra-ui-web` Derivatives Lab Atomic Design Suite (`Options Lab` & `Futures Lab`)** **SHIPPED & VERIFIED**, and Root Plan [`docs/plans/0025`](../docs/plans/0025-crate-consolidation-and-boundary-rationalization.md) (**Crate Consolidation & Boundary Rationalization**) **Tier A (Phases 0–4: `72 → 57` Crates) COMPLETE (2026-12-01..02)**; Tier B (Phases 5–6: `57 → 44`) Ready.
Date: 2026-12-02 · Workspace: `tantra-labs`
Playbook: `docs/future-work-bottoms-up-build-order.md`

## Latest Batch — Plan `0025` Phase 4 Complete (`tantra-ui` + Browser WASM `11 → 5`, 2026-12-02)

- **Executed Plan [`docs/plans/0025`](../docs/plans/0025-crate-consolidation-and-boundary-rationalization.md) Phase 4 (`P4.1`–`P4.3`)** (`tantra-ui` `fbe6bd6`, `tantra-ui-web` `30982b9`):
  - **`P4.1` & `P4.2`**: Folded `tantra-highlight`, `tantra-ui-charts`, `tantra-ui-assets`, and `tantra-ui-client` into `tantra-ui-core::{highlight, charts, assets, client}` (`crates/tantra-ui-core/tests/`), extracted `paper`, `studio_ee`, `simulator`, and `system` from `tantra-ui-app` into `tantra-ui-core` (and `run_embedded_paper_demo` into `tantra-ui-api-wasm::paper`), retired `tantra-ui-app`, and updated `tantra-ui`, `tantra-tui`, `tantra-cli`, and `.github/workflows/ci.yml`.
  - **`P4.3`**: Consolidated `tantra-ui-web/wasm/tantra-ui-web-wasm` into canonical `tantra-ui/crates/tantra-ui-api-wasm` behind optional feature `browser` (`wasm-bindgen`/`js-sys`/`web-sys`, `charts`, `browser_bindings`; `default = []`), keeping native consumers free of `cdylib`/`panic=abort` filename collisions while `tantra-ui-web`'s `npm run wasm:build` builds `--crate-type cdylib` via `cargo rustc` into `src/lib/wasm/` + `public/wasm/`. Closed `tantra-ui-web` gap `0002` and deleted `tantra-ui-web/wasm/tantra-ui-web-wasm`.
  - **Verification**: `tantra-ui` `cargo fmt --check`, `make check`, `clippy --workspace --all-targets --profile prod -- -D warnings`, `clippy -p tantra-ui-api-wasm --features browser --all-targets --profile prod -- -D warnings`, `cargo check --target wasm32-unknown-unknown` (`tantra-ui-core`, `tantra-ui-api-wasm --features browser`), `make prod`, and sequential `cargo test --profile prod` (`tantra-ui-api-wasm --features browser` 59/59, `tantra-ui-core`, `tantra-tui`, `tantra-ui`, and all 10 `tantra-cli` suites 128/128 + `--bin tantra`); `tantra-ui-web` `npm run wasm:build`, `npx tsc --noEmit`, `npm run lint`, `npm test` (251/251), `npm run build`, and `cmp -s` asset parity green.

## Prior Batches (2026-11-28..2026-12-02, collapsed per `.agents/rules/handoff-hygiene.md`)

- **Plan `0025` Phases 0–3 (2026-12-01..02)**: Phase 0 (`tantra-runtime` `dc8aa6e`), Phase 1 (`tantra-market` `10 → 7`: `115e40e`/`9f8f9b3`, `tantra-runtime` `9e6cfeb`, `tantra-agent` `f2aae91`), Phase 2 (`tantra-agent` `18 → 14`: `c0f767a`, `tantra-runtime` `1f4107b`, `tantra-ui` `b26dc04`), Phase 3 (`tantra-runtime` `12 → 10`: `6bbf0a5`, `tantra-agent` `fc3cbd1`).
- **StockMojo-Inspired `Options Lab` & `Futures Lab` Dual-Mount Atomic Suite (`tantra-ui-web`, 2026-11-30)**: Pure-`Decimal` `options-lab.ts` + `futures-lab.ts`, 16 Atomic Design components, and upstream provider gaps `tantra-data 0037`, `tantra-market 0020`, `tantra-runtime 0046`.
- **Root Plan `0024` Phases 0–2 (2026-11-28..30)**: Landed `tantra-core` v12 (`f09f7ef`), `tantra-data` (`e2a8465`/`07d148e`), `tantra-ledger` (`ebe0c4f`/`95e7f15`/`fe0d650`), `tantra-risk` (`86f765d`/`191ee34`), `tantra-market` (`b582ae5`/`b35712d`/`eca937b`), `tantra-exec` (`cebb4ba`/`5a2f242`), `tantra-agent` (`plan 0022`), and `tantra-runtime` (`plan 0014`).

## Immediate Next Step
1. Continue **Root Plan `0025` Tier B (`57 → 44` crates: Phases 5–6)** or **Root Plan `0024` Phase 3 & Phase 4**:
   - **Plan `0025` Phases 5–6** *(after Plan `0019 P4.1` removes `tantra-ledger-journal → tantra-market-finance` and `0019 P2.2`)*: Unify L1 `tantra-ledger` (`6 → 1`), merge `tantra-exec-slicer` → `tantra-exec-router` (`−1`), feature-gate `tantra-runtime-api::client` (`−1`), and revise ADR `0001 §4.2` to retire the 6 zero-consumer umbrella facades (`−6`).
   - **Plan `0024` Phase 3**: `tantra-ffi` Plan `0006` (`v12` wheel codegen + portfolio/dossier/cashflow bindings) and `tantra-strategies` Plan `0007` (UC1–UC3 runnable manifests).
   - **Plan `0024` Phase 4 (`tantra-ui-web` Plan `0019` Phases 1, 2 & 3B + `tantra-ui` Plan `0012`)**: Build the UC1–UC3 `ResearchDossier` Atomic Design workbench (`gap 0088`).

## Operating Invariants
- Toolchain: `cargo 1.97.1` / `rustc 1.97.1`; edition 2024, `rust-version = "1.85"`; canonical build profile is always `prod` (`--profile prod` / `make prod`). Run heavy Cargo test binaries sequentially (including per-bin `--test` batches on `tantra-cli`).
- Zero inline `#[test]` / `#[cfg(test)]` in `src/**/*.rs` (Parallel Test Directory Rule).
- Wire compatibility: `Price`/`Quantity` remain string-encoded decimals (`serde-with-str`); `-0.00` parses to `Decimal::ZERO` semantics.
- All `.agents/rules/`, `.agents/config/project-settings.json`, and `.agents/checklists/` are binding workspace-wide.
- Plan & Gap discipline: cite upstream `docs/{plans,gaps}/XXXX-*.md` at stubs/fallbacks; clean up completed docs and update indexes on closure.
