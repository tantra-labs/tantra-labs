# HANDOFF — tantra-labs

**Status**: one ordered plan for the backlog: [`0027`](../docs/plans/0027-backlog-burn-down.md).
Date: 2027-01-01 · Workspace: `tantra-labs`

## Recently completed (detail in git history and plan 0027 §1.4)

- **AI-First Dynamic 3-Column Agent Workspace, Dhan Basket Bridge & 15-Day Derivatives Roadmap** (root plan [`0039`](../docs/plans/0039-dynamic-ai-agent-workspace-projection-dhan-basket-and-derivatives.md), 2027-01-01): **Phase 1 (L0–L2) & Phase 2 REST/OpenAPI (`tantra-runtime` `0084` items 1–3 REST/screener) completed (2027-01-02)**: `tantra-core` v33 (`WorkspaceProjection`, `UniverseExpr`, `ScreenerQuerySpec`, `BasketExecutionReadiness`, `IndexChurnAction`, strict single-leg per-symbol `OrderBasketProposal::try_new`; closed `core 0027`), `tantra-ledger` (`rebalance_strategic_index_sip` + `net_rebalance_deltas` with dropped-constituent market exits and DP-adjusted proceed recycling; closed `ledger 0035`), `tantra-exec` (`tantra-exec-dhan` + `BrokerName::Dhan` + `ResilientRouter::execute_basket` wave pacing), `tantra-market-compute` (`PortfolioHedgeAnalyzer` + fee-adjusted `ArbitrageOpportunityScanner`; closed `market 0031`), and `tantra-runtime` (`POST /portfolios/{id}/rebalance` dropped-index exit, `POST /baskets/{propose,{ticket_id}/approve}`, `POST /derivatives/{hedge-scan,arbitrage-scan}`, `POST /screener/scans` compound `UniverseExpr` + 52W/return/EMA/ADR/RVOL metrics, `openapi.v2.json` + 5 generated clients in sync). Phase 3 (`agent 0033` + `runtime 0084` ACP/MCP/stream wiring) & Phase 4 (`ui-web 0100`) remain next.
- **Research-First & Dynamic UI Architecture Roadmap** (root plan [`0038`](../docs/plans/0038-research-workbench-dynamic-ui-and-broker-bridge.md), root gap `0037`, 2027-01-01): re-anchored platform architecture from a static SaaS broker app to a **programmable quantitative research workbench with open broker execution** across 4 planes — (1) Living Data & PIT `niftyindices.com` Strategy/Broad/Sector/Thematic Index Plane (`data 0044`, `runtime 0082`, `FreshnessPolicy` rebalance gate), (2) Drawdown/Dip-Aware `CapitalDeploymentPolicy` × `WeightingModel` & Supervised Python `@tantra.extension` `ResearchWorker` (`core 0026`, `ledger 0034`, `ffi 0020`, `runtime 0083`), (3) Argon2id+AES-GCM `CredentialVault` + `tantra-exec-openalgo` + Community Plugins + Multi-Broker/CAS/CSV Portfolio & FIFO Tax-Lot Import (`exec 0023`, `adapters 0023`, `runtime 0083`), and (4) Server-Driven Dynamic Schema/Artifact UI & De-SaaS (`ui-web 0098, 0099`, `ui 0021`). Scheduled as Priority Waves R1–R3 (Steps 55–57 in `0027`, co-executed with Step 54).
- Plan 0037 steps 50–53 in progress (2026-12-30..31): L0 Phase 1 (`core 0024`), L1 risk (`risk plan 0005`) & ledger (`ledger plan 0008`) closed; L2 exec/market partial (`602a588`); step 53 in flight (`tantra-agent` `0031` items 1–2; `tantra-runtime` `0079` items 1–2 + `0080` W1–W3b done (`f840e98` paper books, `cc58819` `POST /positions/convert`); L4 `tantra-ffi` `0018` partially closed (`9d98fc0`/`a6706fd`: generated per-tag sync+async namespaces for all 130 REST ops, `AsyncClient`, generic `/stream`+`/acp` sessions).
- Plan 0038 (2027-01-01): Wave R1 `core 0026` items 1–2 (v31) and `data 0044` catalog (`0d65bf7`); Wave R3 `core 0026` item 3 (v32 `ExtensionManifest`/`ArtifactBlock`/`OrderBasketProposal`, `ddb0531`/`659accc`) and `ffi 0020` (`@tantra.extension` SDK + `python -m tantra.worker` NDJSON host, `21f0582`/`e5ba018`).
- Portfolio accounting (`root plan 0036`, closed) & cash SIP rebalance (`runtime plan 0019`, closed); follow-ups: DP charge adoption (`core 0023`), FY grandfathering (`ledger 0031`), `/reports/tax|fees` (`runtime 0078`).
- Canonical cash-equity ID `NSE:X` (`plan 0033`, `1a3d64d`/`1c30e91`/`0a1018d`); plans `0034` (Livermore) and `0035` (AI strategy builder) filed and deferred behind `0037`/`0038` in `0027`.
- Plan 0027 Phases A–H (steps 0–6, 9–36, 38–46), step 7 (`0028` session lease), and step 8 code items complete.

## Immediate next step

1. Execute **Priority Wave R1 (`0027` Step 55 / `root plan 0038`)**: `core 0026` → `data 0044` (`niftyindices.com` strategy indices + PIT sync + EOD catch-up) → `ledger 0034` (market-down/dip `CapitalDeploymentPolicy`) → `runtime 0082` (`LakehouseHotReloader`, `DataFreshnessDaemon`, `FreshnessPolicy` rebalance gate, `POST /universes/{sync,import}`), followed by Waves R2–R3 (`Steps 56–57`); in parallel: L3 `runtime 0080` W4 (margins, scoped kill switch, restricted scrips; branch `gap-0080-w4` under test) → W5–W7 → `0079` remainder → `0081`; then R3 `runtime 0083` (`ResearchWorker` over the `tantra.worker` protocol in ffi gap 0020).
2. Operator-only live readiness (`0027` §3): Dhan credentials/account/opening cash (`runtime 0053`), NSE price-band comparison (`runtime 0054`), and manual TUI/browser checks (`root 0034`).

## State worth knowing

- **Live execution** is built and tested, but no broker is connected (`tantra-runtime` 0053). `tantra serve` saves trading halts and refreshes price bands. Broker session lease is in SQLite; first broker is Dhan read-only.
- **Risk gate** (ADR [`0008`](../docs/design/0008-shared-in-process-risk-gate.md)): one shared gate on every order path. A crash of the risk or execution actor halts trading; an audited `resume_global_by` resumes it. Limit halts lift only at the IST day change or through `resume_limit_halts_by` (REST: `override_limit_halt`).
- **REST contract**: `tantra-runtime/crates/tantra-runtime-server/schema/openapi.v2.json` is the only source; clients are generated from it (`scripts/check_openapi_drift.py` must say OK, as must `scripts/check_backlog.py`).
- **Data**: the lakehouse has 5-minute bars only for NIFTYBEES, INFY, RELIANCE. `reference/index_membership/date=2026-12-24` holds `nifty50`, `nifty200_alpha30`, `nifty100`, `niftymidcap150` (members stored as `SYMBOL-EQ`; readers return `SYMBOL`). `POST /bars/download` is a yfinance stopgap (runtime gap 0067).
- Per-repo detail: each submodule's `.agents/HANDOFF.md`.

## Operating Invariants

- Toolchain: `cargo 1.97.1` / `rustc 1.97.1`; edition 2024, `rust-version = "1.85"`; build profile is always `prod` (`--profile prod` / `make prod`). Heavy Cargo builds/tests **one workspace at a time** (with `.venv/bin` on `PATH` for `tantra-cli` `test_run_ask_backtest_synthesis`). Use `TMPDIR` under `target/` (`/tmp` is a small tmpfs).
- Zero inline `#[test]` / `#[cfg(test)]` in `src/**/*.rs` (Parallel Test Directory Rule).
- Secrets: Rust holds credentials in `tantra_core::SecretString`; Python adapters use `pydantic.SecretStr`. Credential env contract is `TANTRA_{BROKER}_{FIELD}` with `_FILE` precedence.
- Wire compatibility: `Price`/`Quantity` remain string-encoded decimals (`serde-with-str`); `-0.00` parses to `Decimal::ZERO` semantics.
- All `.agents/rules/`, `.agents/config/project-settings.json`, and `.agents/checklists/` are binding workspace-wide; on closure, delete the gap/plan doc and add its number to the index's used list.
