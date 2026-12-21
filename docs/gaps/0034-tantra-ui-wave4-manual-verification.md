# 0034 — Pending verification: `tantra-ui` Wave 4 and plan 0026 Ph 5/6 (manual checks)

**Status**: open (2026-12-20; extended 2026-12-21 with the checks of gap 0033 and plans 0014, 0020)
**Repos**: `tantra-ui`, `tantra-ui-web`, `tantra-ffi`, `tantra-runtime`, `tantra-docs`

## What was verified (automated, 2026-12-20, `--profile prod`, one workspace at a time)

`cargo fmt --check` + `cargo clippy --workspace --all-targets -D warnings` pass in `tantra-core`, `-risk`, `-ledger`, `-market`, `-exec`, `-agent`, `-runtime`, `-ui`; `wasm32-unknown-unknown` check passes for `tantra-core`, `tantra-risk` (no default features), `tantra-ledger`, `tantra-market-compute`, `tantra-ui-core`, `tantra-ui-wasm` (`--features browser`); `tantra-ui` `cargo test --workspace` and `make prod` pass; `tantra-ui-web` `npx tsc --noEmit` and `npm test` (344) pass; `scripts/fitness/check_fitness.py` OK.

## What is not verified (manual, by the human)

1. **TUI interactive behaviour** (`tantra-ui` gap 0009): inject a panic, send SIGTERM/SIGHUP, resize the window, and confirm the terminal is restored each time.
2. `tantra serve --approval-queue 50` against `tantra-ui-web`: "Stage basket for approval" no longer returns 503 (`tantra-ui-web` gap 0088, closed).
3. `tantra-ui-web`: `npm run lint`, `npm run build` (not run: it breaks a running `next dev`), and a browser smoke of the regenerated `tantra_ui_wasm` bindings (indicators, payoff, `xirr`, `twrrSeries`).
4. `tantra-runtime`: full `make test` (`tantra-runtime-server` ~90 test binaries; overloads the machine, run on a quiet host).
5. `tantra-ffi`: `maturin develop --profile prod`, `pytest -q` (repo has unrelated uncommitted edits); `tantra-docs`: `mkdocs build --strict`; Python gates in `tantra-strategies`/`-adapters`/`-data`.
6. Per-workspace `make test` in core/risk/ledger/market/exec/agent (only clippy/fmt/wasm were run for these in this batch).
7. `tantra-ui-web` in a browser: the research tab (dossier list, risk panel, verification seal), the experimental-analysis tab with real data, and the dockable panes (move, close, reload, layout kept).
8. `tantra-runtime-server` test binaries that compile but were not run after the exact quote and trade change, one at a time on an idle machine: `chat_market_reader_tests`, `chat_projection_tests`, `strategy_loop`, `ticks_tests`, `options_chain`, `trade_journal_writer`, `caller_partitioning`, `auth_fail_closed`, `bootstrap`, `live_execution_serve`, `paper_orders_tests`, `route_registry`, `market_data`, `rest_backtest_l2`, `rest_backtest_l2_parquet`, `portfolio_valuation`, `portfolio_risk`, `portfolio_risk_series_http`, `portfolio_rebalance`, `bar_pump`.
