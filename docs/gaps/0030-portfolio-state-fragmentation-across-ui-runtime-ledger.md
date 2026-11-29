# 0030 — Portfolio state fragmented across three disconnected stores (`localStorage`, `501` runtime stub, OMS-only `SharedLedger`)

**Status**: open
**Provider / Owning Repos**: `tantra-runtime` (`docs/gaps/0040` — closed 2026-11-29, see [closed index](../../tantra-runtime/docs/gaps/README.md); follow-ups [`0043`](../../tantra-runtime/docs/gaps/0043-portfolio-store-and-chat-scoping-follow-ups.md)), `tantra-ledger` (`0023` — closed `ebe0c4f`, see [closed index](../../tantra-ledger/docs/gaps/README.md)), `tantra-ui-web` ([`docs/gaps/0090`](../../tantra-ui-web/docs/gaps/0090-retire-mock-watchlist-research-and-ts-portfolio-risk-duplication.md))
**Master Plan**: [`docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md`](../plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md)

## What's stubbed or fragmented

User portfolio holdings, cash, and risk analytics currently live in **three incompatible, non-communicating stores**:

1. **Web UI browser `localStorage` (`tantra-ui-web/src/lib/portfolios-store.ts`)**: Stores `PortfolioMeta`, `HoldingMeta`, and `TransactionRecord` in `tantra.portfolios.v1` (synced only as an untyped opaque blob inside `Profile.portfolios`), and computes HHI, effective holdings ($N_{\text{eff}}$), correlation, VaR/CVaR, and Euler variance risk shares in TypeScript (`tantra-ui-web/src/lib/portfolio-risk-math.ts` + `/api/portfolio-risk`). Neither `tantra-agent-chat` nor `tantra-agent-mcp` can read it.
2. **Runtime `/portfolio` REST handlers (`tantra-runtime/crates/tantra-runtime-api-rest/src/portfolio.rs`)**: `GET /portfolio`, `/accounts`, `/positions`, and `/holdings` return **`501 not_implemented`** because `tantra_ledger_portfolio::value()` expects mark prices not wired at the handler boundary; meanwhile `portfolio_store.rs` still carries `pub leverage: f64` (Zero-Floats violation) and sync `std::fs` + `std::sync::Mutex`.
3. **Agent `portfolio_view` tool (`tantra-agent-chat-tools/src/portfolio.rs` → `LedgerPortfolioReader`)**: Reads `SharedLedger` (`PaperAccount` / OMS order fills for `"rest-api:<caller>"`), which is completely empty for users whose holdings were added/imported in the Portfolio tab or held across multi-day investment accounts.

## Why

Portfolio UI, paper OMS routing, and chat read tools were built in separate tracks (`tantra-ui-web` Plan `0005`/`0007`, `tantra-runtime` Gap `0017`, `tantra-agent` Plan `0006`) without converging onto a single `Caller`-scoped SQLx + `tantra-ledger-portfolio` valuation service. As a result, when a user asks *"I have ₹1,00,000, find me a good place to invest"* or *"Expecting ₹10,000 monthly savings for 2 yrs, find me a better diversified trade"*, neither in-process Copilot nor external Claude/Gemini MCP can inspect the user's true holdings to prevent single-point accumulation or measure diversification delta.

## How to close it

1. **L1 (`tantra-ledger` gap `0023`)**: Add pure `Decimal` `ConcentrationSnapshot` & `ConcentrationDelta` (HHI, $N_{\text{eff}}$, single-scrip & sector weights, correlation matrix, Euler risk contribution) and `Constraint::GroupBounds` in `tantra-ledger-allocation`. **Done 2026-11-28** (`tantra-ledger` `ebe0c4f`: `concentration::{compute_concentration_snapshot, compute_impact_delta}`).
2. **L3B (`tantra-runtime` gap `0040`)**: Replace `portfolio_store.rs` (`f64` + sync `std::fs`) and `501` `portfolio.rs` handlers with a SQLx-persisted, `Caller`-scoped `PortfolioValuationService` backed by `tantra-ledger-portfolio` + live/EOD `MarkPricePort`, reconciled with OMS `SharedLedger` positions, and expose `/api/v2/portfolios`, `/api/v2/portfolios/{id}/risk`, and `/api/v2/portfolios/{id}/impact`. Wire `LedgerPortfolioReader` to this unified service.
3. **L5B (`tantra-ui-web` gap `0090`)**: Migrate `portfolios-store.ts` (one-time transparent migration from `Profile.portfolios` / `localStorage`) and `PortfolioRiskTab` onto `/api/v2/portfolios`, retiring `portfolio-risk-math.ts` and `/api/portfolio-risk`.
