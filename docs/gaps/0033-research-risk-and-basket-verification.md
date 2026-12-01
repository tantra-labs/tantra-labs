# 0033 — Pending verification: Research dossier risk panel, basket staging, runtime gap 0050

**Status**: open (2026-12-01; E2E part done 2026-12-02)
**Repos**: `tantra-runtime`, `tantra-ui-web` (consumer), `tantra-ui` (serve flag)

## What's not verified yet

The code is committed and its targeted checks passed, and the E2E specs now pass (see below). The full
runtime suite has not completed (it saturates the machine; see "Automated runs"):

- `tantra-runtime` full `make test` and `make prod` after gap 0050 slice 2 (`GET /portfolios/{id}/risk?range=`).
  Passed so far: `cargo clippy --workspace --all-targets --profile prod -D warnings`, and the
  `portfolio_risk_series_http` (6), `portfolio_risk` (6), `portfolio_risk_series` (9),
  `openapi_conformance`, `route_registry` test binaries. The previous full `make test` (840 passed, before slice 2)
  and `make prod` were green.

## Manual checks (running app: runtime on :8000 rebuilt from current `tantra-ui` + `tantra-runtime`, `next dev` on :3000)

1. **Portfolio detail → Risk tab** (Portfolio panel → select a portfolio → "Open details & risk", or the command palette, or `/workspace?open=portfolio-detail&portfolioId=<id>`; tabs are Overview / Holdings / Activity / Risk / Settings): switch ranges 3M…5Y. Metric cards fill from the runtime (no `/api/portfolio-risk`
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

## Automated runs

- **Done 2026-12-02** (ui-web `6d01a8b`): `research-dossiers.spec.ts` with UC1 split into three tests
  (receipt drawer, order ticket, basket staging + approval) and `t21-5-scene-workbench.spec.ts` with the
  Copilot mock answering `/api/acp` as well as `/api/chat`: 10/10 pass against `next dev` on :3000 (39 s).
- **Still owed**: the `tantra-runtime` full suite after gap 0050 slice 2. Do NOT use `make -C tantra-runtime test`:
  it links ~40 ThinLTO `tantra-runtime-api-rest` test binaries at `-j16` and on 2026-12-02 ran 6 h without
  finishing (RAM exhausted); it was stopped. Run it on an idle machine one binary at a time, e.g.
  `cd tantra-runtime && for t in $(ls crates/tantra-runtime-api-rest/tests/*.rs | xargs -n1 basename | sed 's/\.rs$//'); do cargo test -p tantra-runtime-api-rest --test "$t" --profile prod -j4 || break; done`,
  then `cargo test --workspace --exclude tantra-runtime-api-rest --profile prod -j4` and `make -C tantra-runtime prod`.

## How to close it

Record the results here, fix anything that fails, then close this gap and update the index.
