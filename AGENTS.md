# Tantra Labs (व्यापार) — Agent Instructions

Canonical instructions for all coding agents (Claude, Gemini, Antigravity, OpenCode, Cursor, Codex) and subagents. This file is the single copy; `.agents/AGENTS.md` only points here. Binding detail lives in `.agents/rules/*.md` (inherited by all submodules via `<repo>/.agents/rules -> ../../.agents/rules`); machine-readable settings in `.agents/config/project-settings.json`; checklists in `.agents/checklists/`.

## 1. `.agents/` layout
`.agents/` (workspace root and per repo) holds `README.md`, `AGENTS.md` (pointer), `HANDOFF.md` (active handoff state), `settings.json` (tool permissions), `config/{config,project-settings}.json`, `rules/`, `checklists/{design-review,pre-commit-gate}.md`, `skills/`. `.claude` and `.gemini` are symlinks to `.agents`; standalone `.claude`/`.gemini`/`.cursor`/`.vscode` dirs with duplicate prompts or state are forbidden.
`HANDOFF.md` records Phase/Slice Status, Decisions & Discoveries, Immediate Next Step, Operating Invariants, and is trimmed in the same edit that makes anything stale (`rules/handoff-hygiene.md`).

## 2. Architecture (`rules/architecture-and-coupling.md`)
| Tier | Subsystem | Dir | Lang | Responsibility |
|---|---|---|---|---|
| L0 | Kernel | `tantra-core/` | Rust | value objects (`Price`, `Quantity`, `Money`), wire contracts, OpenAPI 3.1 `schemars` schemas, `ports.rs`, `Decision` |
| L1 | Heart | `tantra-ledger/` | Rust | OMS state machine, FIFO tax lots, double-entry journal, allocation, performance |
| L1 | Gate | `tantra-risk/` | Rust | sub-15 µs pre-trade risk (SEBI algo ID, OTR breakers, price bands, reduce-only, freeze limits) |
| L2 | Eye | `tantra-market/` | Rust | broker WebSockets, tick coalescing, 100+ indicators, pricing, finance costs, Parquet lakehouse |
| L2 | Hand | `tantra-exec/` | Rust | rate limiter, freeze slicer, TOTP auth, `ResilientRouter`, hash-chained audit WAL |
| L3 | Agent | `tantra-agent/` | Rust+Py | research loop, MCP server, prompt replayer, chat tools, Odysseus synthesizer |
| L3 | House | `tantra-runtime/` | Rust | actor pipeline, REST/WS API, Strategy Tester, SQLx persistence, Strategy Enhancer |
| L4 | Soul | `tantra-ffi/` | Rust (PyO3) | `tantra` wheel, Arrow C-Stream `PyCapsule` bridge, `StrategyRunner` |
| L5 | Face | `tantra-ui/`, `tantra-ui-web/` | Rust/TS | CLI, TUI, WASM Studio; Next.js app |
| L6 | Python | `tantra-strategies/`, `-adapters/`, `-data/`, `-examples/`, `-docs/` | Py/DuckDB/MD | strategy SDK, broker ACL adapters, lakehouse, examples, MkDocs |

Dependencies flow strictly `L6 → … → L0`; no cycles, no upward edges. Agent rules R1–R4 are CI tests (`tantra-agent-chat/tests/dependency_rules.rs`). Inject `Arc<dyn BrokerExecutor>`; never wire concrete brokers or spawn runtimes in strategy code. Pipeline: `MarketEvent → Feed → SignalEvent → Strategy/AI → OrderEvent → tantra-risk gate → tantra-exec router → FillEvent → tantra-ledger OMS → LedgerEvent`.

## 3. Standing invariants (details in rules)
- **Design** (`interface-first-and-modularity`, `coding-and-ddd`): ports/Protocols before impls; typed errors, explicit `PortError::unavailable` (never fake empties); single-source DTOs from `tantra-core`; zero I/O and zero clock in domain crates; **zero floats** for money/qty/fees/margin (Decimal only); WASM-targetable compute crates; rich aggregates; `tantra`/`TANTRA_` naming only.
- **Testing** (`testing-and-verification`): tests live only in `tests/` parallel to `src/` (no inline `#[test]`); TDD; proptest/hypothesis + golden vectors; negative security tests.
- **Scale** (`scalability-and-concurrency`): bounded channels + `BackpressurePolicy`; no sync I/O or global `std::sync::Mutex` on Tokio; no nested `block_on`; capped bodies; restart-safe state via `tantra-runtime-persistence`.
- **Security** (`security-and-secrets`): fail-closed auth for every configured mode; tenant isolation by `Caller`; unique idempotency keys; audited crypto, full JWT validation, redacted+zeroized secrets; parameterized SQL, no `eval`; AI output is untrusted → closed `Decision` through `RiskEngine`.
- **Design lineage**: Jesse (declarative `Strategy`), Lean/QuantDinger (Data/Alpha/Portfolio/Execution/Risk split), NautilusTrader (actor core, injected clock, research-live parity), StockSharp (indicators, slicers, Odysseus), NoFX (untrusted AI + closed grammar + risk gate + SHA-256 prompt replay). Rust owns feeds, coalescing, risk, OMS, routing, ledger; Python owns strategy authoring, ML, DuckDB/Polars research, bridged by `tantra-ffi`.

## 4. Verification matrix
- **Rust**: `cargo fmt --check`, `cargo clippy --workspace --all-targets --profile prod -- -D warnings`, `make check`, `make test`, `make prod` (if `tantra-runtime-api-rest` OOMs at LTO link: `make check` + targeted test binaries).
- **Python**: `ruff check . && ruff format --check .`, `mypy --strict`, `pytest -v`. **FFI**: `cargo check --workspace --profile prod`, `maturin develop --profile prod`, `pytest -q`.
- **Web (`tantra-ui-web`)**: `npx tsc --noEmit`, `npm run lint`, `npx vitest run`, `npm run build`. **Docs**: `mkdocs build --strict`.

## 5. Binding operational rules
1. **Build** (`build-discipline`): profile is always `prod`; never bare `cargo build/check/test` or `--release`; run `make prod` before finishing any Rust-modifying turn.
2. **Subagents** (`subagent-discipline`, `no-recon`): ≤2 alive; self-contained prompts with verified paths/signatures/verify commands; subagents write first and return one precise question if a fact is missing.
3. **Gaps/plans** (`gap-tracking`): any stub/mock/workaround files `docs/{gaps,plans}/XXXX-*.md` in the **upstream provider repo**, cited in code and commit; remove + index closed items.
4. **HANDOFF** (`handoff-hygiene`): update and trim `.agents/HANDOFF.md` in the same change.
5. **Checklists**: run `.agents/checklists/design-review.md` before architectural/interface changes and `.agents/checklists/pre-commit-gate.md` before completing any turn.
