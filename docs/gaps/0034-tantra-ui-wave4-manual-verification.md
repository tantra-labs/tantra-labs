# 0034 — Pending verification: `tantra-ui` Wave 4 and plan 0026 Ph 5/6 (manual checks)

**Status**: open (2026-12-20)
**Repos**: `tantra-ui`, `tantra-ui-web`, `tantra-ffi`, `tantra-runtime`, `tantra-docs`

## What was verified (automated, 2026-12-20, `--profile prod`, one workspace at a time)

`cargo fmt --check` + `cargo clippy --workspace --all-targets -D warnings` pass in `tantra-core`, `-risk`, `-ledger`, `-market`, `-exec`, `-agent`, `-runtime`, `-ui`; `wasm32-unknown-unknown` check passes for `tantra-core`, `tantra-risk` (no default features), `tantra-ledger`, `tantra-market-compute`, `tantra-ui-core`, `tantra-ui-wasm` (`--features browser`); `tantra-ui` `cargo test --workspace` and `make prod` pass; `tantra-ui-web` `npx tsc --noEmit` and `npm test` (344) pass; `scripts/fitness/check_fitness.py` OK.

## What is not verified (manual, by the human)

1. **TUI interactive behaviour** (`tantra-ui` gap 0009): inject a panic, send SIGTERM/SIGHUP, resize the window, and confirm the terminal is restored each time.
2. `tantra serve --approval-queue 50` against `tantra-ui-web`: "Stage basket for approval" no longer returns 503 (`tantra-ui-web` gap 0088).
3. `tantra-ui-web`: `npm run lint`, `npm run build` (not run: it breaks a running `next dev`), and a browser smoke of the regenerated `tantra_ui_wasm` bindings (indicators, payoff, `xirr`, `twrrSeries`).
4. `tantra-runtime`: full `make test` (`tantra-runtime-server` ~90 test binaries; overloads the machine, run on a quiet host).
5. `tantra-ffi`: `maturin develop --profile prod`, `pytest -q` (repo has unrelated uncommitted edits); `tantra-docs`: `mkdocs build --strict`; Python gates in `tantra-strategies`/`-adapters`/`-data`.
6. Per-workspace `make test` in core/risk/ledger/market/exec/agent (only clippy/fmt/wasm were run for these in this batch).
