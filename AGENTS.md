# Tantra Labs (व्यापार) — Agent Instructions
Canonical single-copy instructions for all agents and subagents. Multi-repo Rust/Python trading platform (data, risk, OMS/ledger, routing, AI agents, UI). `.claude`/`.gemini` symlink to `.agents`.

## Tiers (deps flow strictly L6 -> L0; no cycles, no upward edges)
L0 `tantra-core` kernel: value objects, wire contracts, ports, `Decision` | L1 `tantra-ledger` OMS/lots/journal, `tantra-risk` pre-trade gate | L2 `tantra-market` feeds/indicators, `tantra-exec` router/auth/audit | L3 `tantra-agent` research/MCP, `tantra-runtime` actors/API | L4 `tantra-ffi` PyO3 wheel | L5 `tantra-ui`, `tantra-ui-web` | L6 `tantra-strategies`/`-adapters`/`-data`/`-examples`/`-docs`.
Agent rules R1-R4 are CI tests (`tantra-agent-chat/tests/dependency_rules.rs`). Inject `Arc<dyn BrokerExecutor>`; never wire concrete brokers in strategy code.

## Invariants
- Ports/Protocols before impls; typed errors; `PortError::unavailable`, never fake empties; DTOs single-sourced in `tantra-core`.
- Zero I/O and zero clock in domain crates; zero floats for money/qty/fees/margin (Decimal only); `tantra`/`TANTRA_` naming only.
- Tests only in `tests/` (no inline `#[test]`); TDD; property tests + golden vectors; negative security tests.
- Bounded channels + `BackpressurePolicy`; no sync I/O or global `std::sync::Mutex` on Tokio; no nested `block_on`; capped bodies; restart-safe state.
- Fail-closed auth; tenant isolation by `Caller`; unique idempotency keys; audited crypto, redacted+zeroized secrets; parameterized SQL, no `eval`.
- AI output is untrusted: closed `Decision` through `RiskEngine`.

## Verification
- Rust: `cargo fmt --check`; `cargo clippy --workspace --all-targets --profile prod -- -D warnings`; `make check`; `make test`; `make prod`.
- Python: `ruff check . && ruff format --check .`; `mypy --strict`; `pytest -v`.
- FFI: `cargo check --workspace --profile prod`; `maturin develop --profile prod`; `pytest -q`.
- Web: `npx tsc --noEmit`; `npm run lint`; `npx vitest run`; `npm run build`.
- Docs: `mkdocs build --strict`.

## Binding operational rules
1. Build: profile always `prod`; never bare `cargo build/check/test` or `--release`; `make prod` before finishing any Rust-modifying turn.
2. Subagents: one per role, <=3 alive (one coder, one tester, one reviewer; non-overlapping tasks, only the coder edits); self-contained prompts with verified paths/signatures/verify commands; write first, return one precise question if a fact is missing (no recon).
3. Gaps/plans: any stub/mock/workaround files `docs/{gaps,plans}/XXXX-*.md` in the upstream provider repo, cited in code and commit.
4. HANDOFF: update and trim `.agents/HANDOFF.md` in the same change.
5. Checklists: `.agents/checklists/design-review.md` before architectural/interface changes; `pre-commit-gate.md` before completing any turn.

## Rules index
`.agents/rules/*.md` are path-scoped (load when touching matching files): architecture-and-coupling, build-discipline, coding-and-ddd, interface-first-and-modularity, scalability-and-concurrency, testing-and-verification, security-and-secrets, gap-tracking, handoff-hygiene. `subagent-discipline` is always loaded. Each repo's own `AGENTS.md` lists the skills and rules its subagents need.
