# HANDOFF — tantra-labs

**Status**: Architecture Design [`docs/design/0007`](../docs/design/0007-autonomous-verifiable-portfolio-aware-research-and-ui.md) + Master Plan [`docs/plans/0024`](../docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md) + per-tier plans/gaps across all L0–L6 repos (**Autonomous Verifiable Portfolio-Aware Research & Live Research Tab UI**) **PLANNED & INDEXED**; Phase 0 (`tantra-core` plan 0007 + `tantra-data` plan 0012) **COMPLETE**; runtime-api `v11` downstream migration (`tantra-ffi`, `tantra-docs`, `tantra-examples`, `tantra-ui`) **COMPLETE**.
Date: 2026-11-28 · Workspace: `tantra-labs`
Playbook: `docs/future-work-bottoms-up-build-order.md`

## Latest Batch — Autonomous Verifiable Portfolio-Aware Research Architecture & Per-Tier Plans/Gaps (2026-11-28)

- **Top-Level Architecture & Master Plan (`tantra-labs/docs/`)**:
  - [`docs/design/0007-autonomous-verifiable-portfolio-aware-research-and-ui.md`](../docs/design/0007-autonomous-verifiable-portfolio-aware-research-and-ui.md): Dual-mode LLM parity (in-process ACP `/api/v2/acp` + external Claude/Gemini MCP `/api/v2/mcp`), 7-stage verifiable thought protocol (`VerificationReceipt`), end-to-end math/tool pipelines for UC1 (`₹1,00,000` capital deployment), UC2 (`₹10,000` options feasibility & fee-drag gate), and UC3 (`₹10,000/mo × 24m` SIP + swing diversification), Research Tab Atomic Design (`6 Atoms`, `7 Molecules`, `5 Organisms`), and 9-surface cross-tier de-duplication matrix.
  - [`docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md`](../docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md) + root gaps `0030`–`0032`.
- **Per-Tier Plans & Gaps Filed & Indexed Across L0–L6**:
  - **L0 `tantra-core`** ✅ (2026-11-28, `tantra-core` `f09f7ef`): Plan `0007` / Gaps `0011`–`0012` implemented and closed — `ResearchDossier`, `VerificationReceipt`, `PortfolioImpactDelta`, `CashFlowSchedule`, `OptionsCapitalCheck`, `FeeSchedulePort`; `SCHEMA_VERSION` v12 frozen. Downstream must regenerate for v12 (`tantra-ffi` gap 0012) (`FeeSchedulePort` implemented by `tantra-market` `b35712d`).
  - **L1 `tantra-ledger`** ✅ (2026-11-28, `tantra-ledger` `ebe0c4f`/`95e7f15`/`fe0d650`): Plan `0007` / Gaps `0023`–`0024` closed — `Constraint::GroupBounds`, `concentration::compute_impact_delta` (L0 `PortfolioImpactDelta`), `multi_period_cashflow_optimize`, `xirr`/`twrr_series`, `mpo.rs` dedup. Consumers: `tantra-ui-web` gap 0090 can retire `portfolio-risk-math.ts`; L3 wiring in Phase 2.
  - **L1 `tantra-risk`** ✅ (2026-11-28, `tantra-risk` `86f765d`/`191ee34`): Plan `0004` / Gaps `0016`–`0017` closed — `RiskEngine::check_options_suitability` (L0 `OptionsCapitalCheck`) and `check_portfolio_concentration` (single-scrip / underlying / sector / N_eff), `ToolRiskHint::{LocalWrite, ExternalSideEffect}` + `McpToolAnnotations`. Caller-fed: margin from `tantra-exec` `0005`, fees from `tantra-market` `0007`, classification/equity from L3 (Phase 2).
  - **L2 `tantra-market`** ✅ (2026-11-28, `tantra-market` `b35712d`/`eca937b`): Plan `0007` / Gap `0017` closed — `IndiaFeeSchedule` (Decimal `FeeSchedulePort`; MCX/CDS follow-up gap `0018`), `estimate_structure_round_trip`, `evaluate_option_structure` (payoff/break-even/Greeks/capital estimate).
  - **L2 `tantra-exec`**: `tantra-exec` Plan `0005`, Gap `0013` (`PaperExchange::deposit_cash` + basket margin + buy-hedge-first spread sequencer).
  - **L3 `tantra-agent` & `tantra-runtime`**: `tantra-agent` Plan `0022`, Gaps `0022`–`0023` (unified `ToolCatalog`, R1/R4 dep cleanup in `tantra-agent-mcp`, `calc.rs` dedup, 4 specialist `AgentSpec`s + `publish_research_dossier`); `tantra-runtime` Plan `0014`, Gaps `0040`–`0042` (`PortfolioValuationService` fixing `501` `/portfolio`, `/api/v2/mcp` + `ResearchDossierStore` + `/api/v2/stream` live push, `CashFlowSchedule` backtest).
  - **L6 `tantra-data`** ✅ (2026-11-28, `tantra-data` `e2a8465`/`07d148e`, `tantra-market` `5fb22ae`): Plan `0012` / Gap `0035` closed — NFO contract/lot master, NSE index EOD (NIFTY 50, INDIA VIX), index-constituent/ETF classifications in Lakehouse v3; Rust `ClassificationsProjectionReader`. Follow-up gap `0036`.
  - **L4–L6 `tantra-ffi`, `tantra-ui`, `tantra-ui-web`, `tantra-strategies`, `tantra-data`, `tantra-docs`**: `tantra-ffi` Plan `0006` / Gap `0012`; `tantra-ui` Plan `0012` / Gap `0012`; `tantra-ui-web` Design `0003` + Plan `0019` / Gaps `0088`–`0090`; `tantra-strategies` Plan `0007` / Gap `0019`; `tantra-data` Plan `0012` / Gap `0035`; `tantra-docs` Plan `0007` / Gap `0007`.

## Prior batches (2026-11-06..2026-11-28, collapsed per `.agents/rules/handoff-hygiene.md`)

- **`tantra-agent` `0011` + `0012` (2026-11-28)**: 0011 — MCP `run_backtest`/`optimize_strategy` submit runtime `/api/v2/backtests`/`sweeps` jobs via `RunJobPort`, `explain_decision` reads the hash-chained decision audit WAL + recorded `RiskOutcome` (agent `0d60ba8`/`f3da2db`/`b58797e`/`2682089`); follow-ups agent gaps 0020 (`evaluate_metrics` floats), 0021 (no composition root runs a `TraderLoop` with the audit writer). 0012 — `ToolRisk::Trade` never session-granted, closed `TradeIntent` without model algo id (agent `51a5431`); runtime sink injects `REST_ALGO_ID`, dry-runs `check_decision` on a cloned engine, fails closed without gate/session, caps pending intents (runtime `42b0d86`/`8b70f81`). Known: approved-intent execution must re-run the live gate (runtime gap 0007 item 17).

- **Runtime-API `v11` Downstream Sync (2026-11-28)**: Regenerated `tantra-ffi/schema/*` (`make py-build`/`py-test`/`prod` green), `tantra-docs/docs/api/api-reference.md` (`mkdocs build --strict` green), `tantra-examples` `07_run_via_client.py` (`5/5`), and verified `tantra-ui`.
- **Wave 0 Closures (2026-11-24..28)**: `tantra-core` `0003`/`0004`/`0005`/`0008`, `tantra-risk` `0006`/`0007`, `tantra-agent` `0011`, `tantra-runtime` `0020`/`0028`, `tantra-ledger` `0014`, `tantra-market` `0010`, `tantra-exec` `0004`, `tantra-adapters` `0008`, `tantra-data` `0027`, plus Zed Python/Rust diagnostics across `tantra-strategies`/`tantra-ffi`/`tantra-market`.

## Immediate Next Step
1. Continue **Root Plan `0024` Phase 1 L2** (`tantra-exec` `0005`); Phase 0, Phase 1 L1 (`tantra-ledger` `0007`, `tantra-risk` `0004`) and `tantra-market` `0007` are done. Follow-up: `tantra-data` gap 0036 (F&O tick size / freeze qty). Or continue remaining Design Review (`0021`) gaps (`tantra-runtime` `0039`, `tantra-ui-web` `0079`, `tantra-ui` `0008`).

## Operating Invariants
- Toolchain: `cargo 1.97.1` / `rustc 1.97.1`; edition 2024, `rust-version = "1.85"`; canonical build profile is always `prod` (`--profile prod` / `make prod`). Run heavy Cargo test binaries one by one sequentially.
- Zero inline `#[test]` / `#[cfg(test)]` in `src/**/*.rs` (Parallel Test Directory Rule).
- Wire compatibility: `Price`/`Quantity` remain string-encoded decimals (`serde-with-str`); `-0.00` parses to `Decimal::ZERO` semantics.
- All `.agents/rules/`, `.agents/config/project-settings.json`, and `.agents/checklists/` are binding workspace-wide.
- Plan & Gap discipline: cite upstream `docs/{plans,gaps}/XXXX-*.md` at stubs/fallbacks; clean up completed docs and update indexes on closure.
