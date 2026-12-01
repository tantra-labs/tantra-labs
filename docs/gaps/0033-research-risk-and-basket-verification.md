# 0033 — Pending verification: Research dossier risk panel, basket staging, runtime gap 0050

**Status**: open (2026-12-01)
**Repos**: `tantra-runtime`, `tantra-ui-web` (consumer), `tantra-ui` (serve flag)

## What's not verified yet

The code is committed and its targeted checks passed, but these runs were stopped before they finished
(the full Rust suite saturated the machine and pushed the Playwright run over its time budget):

- `tantra-runtime` full `make test` and `make prod` after gap 0050 slice 2 (`GET /portfolios/{id}/risk?range=`).
  Passed so far: `cargo clippy --workspace --all-targets --profile prod -D warnings`, and the
  `portfolio_risk_series_http` (6), `portfolio_risk` (6), `portfolio_risk_series` (9),
  `openapi_conformance`, `route_registry` test binaries. The previous full `make test` (840 passed, before slice 2)
  and `make prod` were green.
- `tantra-ui-web` Playwright `tests/e2e/research-dossiers.spec.ts`: UC2, UC3 (incl. the new risk panel
  assertions), UC1-basket-503 and mode switch pass; the long UC1 test timed out under load at a different
  step each run (button present in the page snapshot). `tsc`, lint and the 240 node tests pass.
- `tests/e2e/t21-5-scene-workbench.spec.ts` "Copilot OverlayScene block…" fails: the spec mocks `/api/chat`, but
  AgentPane moved to ACP (ui-web `5d966e9`). Pre-existing; the spec needs an ACP mock.

## Manual checks (running app: runtime on :8000 rebuilt from current `tantra-ui` + `tantra-runtime`, `next dev` on :3000)

1. **Portfolio detail → Risk tab** (the Portfolio panel has no link to it: open the command palette, pick the portfolio under "portfolios", or go to `/workspace?open=portfolio-detail&portfolioId=<id>`; tabs are Overview / Holdings / Activity / Risk / Settings): switch ranges 3M…5Y. Metric cards fill from the runtime (no `/api/portfolio-risk`
   call in the network tab; requests go to `/api/runtime/portfolios/{id}/risk?range=…`). Holdings without daily
   bars are listed as excluded with a reason, not shown as 0. The footer says "Computed by the runtime…".
2. **Research tab with a dossier** (publish one from the Copilot or an MCP client): below the dossier view,
   "Your portfolio today · correlation & risk shares (1Y)" shows the correlation table and Euler risk shares
   (summing to about 100%), labelled with the workspace's first portfolio.
3. **Basket staging**: in a ₹1,00,000 capital-deployment dossier, "Stage basket for approval":
   - runtime started without the approval queue → message "The runtime approval queue is off…", nothing placed;
   - with the queue on (needs `tantra serve --approval-queue N`, tantra-ui gap 0013, or `ServeConfig.orders`) →
     "Staged N orders for approval"; pressing it again → "already waiting"; the Approval queue card lists the
     orders with decimal qty/price; Approve sends one through the risk gate to the paper account.
4. **Receipt drawer**: click a backtest run id → inline summary (status, trades, Sharpe, return, drawdown).

## Automated runs to finish (when the machine is idle)

- `make -C tantra-runtime test && make -C tantra-runtime prod`
- `cd tantra-ui-web && PLAYWRIGHT_NO_WEBSERVER=1 PLAYWRIGHT_BASE_URL=http://127.0.0.1:3000 npx playwright test tests/e2e/research-dossiers.spec.ts`
  (if UC1 still times out on an idle machine, split it into smaller tests rather than raising the timeout).

## How to close it

Record the results here, fix anything that fails, then close this gap and update the index.
