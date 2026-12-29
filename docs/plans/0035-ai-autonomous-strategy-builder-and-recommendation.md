# 0035 — AI-Driven Screening, Strategy Builder, Optimization & Recommendation

**Status**: Proposed (2026-12-28; on hold in `0027` §4 until scheduled)  
**Target Scope**: `tantra-core`, `tantra-runtime`, `tantra-agent`

---

## 0. Objective

Enable the AI agent (`tantra-agent` chat & MCP) to perform end-to-end **screening, technical analysis, hypothesis testing, parameter optimization, and trade/strategy recommendation** without maintaining a proliferation of static strategy files:

1. **Ephemeral Sandbox Portfolios & Watchlists**: Let the agent create/discard temporary caller-scoped portfolios (and TTL watchlists) seeded from `catalog_screen` / `UniversePort` results.
2. **Declarative Strategy Builder IR**: Compose entry/exit predicates, `IndicatorCatalog` indicators, `PatternPort` triggers, `TradeManager` stop/target presets, and sizing rules in a single `Decimal`-only JSON/DTO spec—evaluated and swept without writing new Rust/Python strategy files.
3. **Multi-Symbol Watchlist/Portfolio Loop**: Run and sweep declarative strategies across a `watchlist_id` or `temp_portfolio_id` in one call.
4. **Bulk Technicals & Regime Snapshot**: Fetch causal `Decimal` indicator values, ATR/ADR%, regime state, and pattern hits across a symbol list in a single turn.
5. **Diagnostic Attribution & Trial Scratchpad**: Return stop-reason breakdowns, MFE/MAE, and regime-split metrics so the agent reasons about *why* to tweak parameters, plus a session-scoped experiment ledger (`record_trial` / `compare_trials`) immune to context compaction.

---

## 1. Per-Repo Gaps

| Order | Repo | Gap | Summary |
|---|---|---|---|
| 1 | `tantra-core` | [`0022`](../../tantra-core/docs/gaps/0022-declarative-strategy-builder-ir.md) | `Decimal`-only declarative Strategy Builder IR (`StrategyBuilderSpec`, predicates, indicator refs, stop/sizing bindings) |
| 2 | `tantra-runtime` | [`0077`](../../tantra-runtime/docs/gaps/0077-ephemeral-portfolio-strategy-builder-and-diagnostics.md) | Ephemeral portfolio CRUD, declarative Strategy Builder eval/sweep over watchlists/portfolios, bulk technicals snapshot, and diagnostic attribution |
| 3 | `tantra-agent` | [`0030`](../../tantra-agent/docs/gaps/0030-ai-strategy-builder-technicals-and-trial-tools.md) | `create_temp_portfolio` / `delete_temp_portfolio`, `strategy_builder_run` / `sweep`, `compute_technicals_snapshot`, and session `record_trial` / `compare_trials` tools |

---

## 2. Design & Safety Guardrails

- **Untrusted AI Output**: All generated strategies, parameter tweaks, and recommendations remain advisory (`Decision` / `TradePlan` / `ResearchDossier`) and must pass `RiskEngine` before any live/paper order.
- **Tenant & Sandbox Isolation**: Ephemeral portfolios/watchlists are strictly `Caller`-scoped, tagged `ephemeral: true` with bounded TTL/counts, and cannot mutate user-owned live portfolios.
- **Bounded Compute**: Enforce caps on symbol count, bar lookback, indicator count, and sweep grid cardinality in `tantra-runtime` and `tantra-agent` schemas.
