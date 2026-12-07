# 0030 — Portfolio state fragmented across three disconnected stores (`localStorage`, `501` runtime stub, OMS-only `SharedLedger`)

**Status**: open (`tantra-ledger 0023`, `tantra-runtime 0040`, and `tantra-ui-web 0090` closed; follow-up `tantra-runtime 0043` & `tantra-ui-web 0093` client/lot-SIP parity remain)
**Provider / Owning Repos**: `tantra-runtime` (`docs/gaps/0040` — closed 2026-11-29, see [closed index](../../tantra-runtime/docs/gaps/README.md); follow-ups [`0043`](../../tantra-runtime/docs/gaps/0043-portfolio-store-and-chat-scoping-follow-ups.md)), `tantra-ledger` (`0023` — closed `ebe0c4f`, see [closed index](../../tantra-ledger/docs/gaps/README.md)), `tantra-ui-web` (`0090` — closed `086334e` 2026-12-02, see [closed index](../../tantra-ui-web/docs/gaps/README.md); follow-up [`0093`](../../tantra-ui-web/docs/gaps/0093-client-portfolio-lot-sip-backtest-and-strategy-catalog.md))
**Master Plan**: [`docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md`](../plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md)

## What's stubbed or fragmented

User portfolio holdings, cash, and risk analytics originally lived in **three incompatible, non-communicating stores**:

1. **Web UI browser `localStorage` (`tantra-ui-web/src/lib/portfolios-store.ts`)**: Originally kept TS risk/fee formulas (`portfolio-risk-math.ts`, `indian-charges.ts`, `/api/portfolio-risk`). `0081`/`0090` retired the duplicate TS risk/fee math onto runtime `/portfolios/{id}/risk` and WASM `IndiaFeeSchedule`; remaining client lot-SIP backtest/rebalance parity is tracked in `tantra-ui-web` `0093`.
2. **Runtime `/portfolio` REST handlers (`tantra-runtime/crates/tantra-runtime-api-rest/src/portfolio.rs`)**: `0040` implemented SQLx-persisted `PortfolioValuationService`; follow-up hardening remains in `tantra-runtime` `0043`.
3. **Agent `portfolio_view` tool (`tantra-agent-chat-tools/src/portfolio.rs` → `LedgerPortfolioReader`)**: Unifying OMS `SharedLedger` with the SQLx portfolio store (`tantra-runtime 0043`).

## Why

Portfolio UI, paper OMS routing, and chat read tools were built in separate tracks (`tantra-ui-web` Plan `0005`/`0007`, `tantra-runtime` Gap `0017`, `tantra-agent` Plan `0006`) without converging onto a single `Caller`-scoped SQLx + `tantra-ledger-portfolio` valuation service. As a result, when a user asks *"I have ₹1,00,000, find me a good place to invest"* or *"Expecting ₹10,000 monthly savings for 2 yrs, find me a better diversified trade"*, neither in-process Copilot nor external Claude/Gemini MCP can inspect the user's true holdings to prevent single-point accumulation or measure diversification delta.

## How to close it

1. **L1 (`tantra-ledger` gap `0023`)**: Add pure `Decimal` `ConcentrationSnapshot` & `ConcentrationDelta` (HHI, $N_{\text{eff}}$, single-scrip & sector weights, correlation matrix, Euler risk contribution) and `Constraint::GroupBounds` in `tantra-ledger-allocation`. **Done 2026-11-28** (`tantra-ledger` `ebe0c4f`: `concentration::{compute_concentration_snapshot, compute_impact_delta}`).
2. **L3B (`tantra-runtime` gap `0040`, follow-up `0043`)**: `0040` landed SQLx-persisted `/api/v2/portfolios`, `/risk`, and `/impact`; close `0043` follow-ups (store & chat scoping).
3. **L5B (`tantra-ui-web` gap `0090` ✅ `086334e`, follow-up `0093`)**: Duplicate TS risk math & `/api/portfolio-risk` retired; complete `0093` once `runtime 0056` + `ui 0015` land in Wave 4.
