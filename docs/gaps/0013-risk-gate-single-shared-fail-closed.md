# 0013 — Pre-trade risk gate is not single, shared or fail-closed

**Status**: open (narrowed 2026-12-03)
**Filed**: 2026-11-23 — workspace design review (root plan 0021) · **Kind**: design-flaw · **Severity**: critical
**Plan**: [0021](../plans/0021-workspace-design-review-2026-11.md)

## What's stubbed or hardcoded

The risk gate is meant to be the one non-bypassable path for every order. Today it is none of single, shared or fail-closed. Missing reference data (price band, freeze limit, reference price, equity) skips the check instead of rejecting. `Decision::ModifyOrder` bypasses global halt, algo halt, registry and circuit checks. Several independent `RiskEngine` instances exist per process with no shared kill switch or persistence. The risk actor blocks its mailbox awaiting broker acks. The Python `tantra.risk` never reaches the compiled engine, strategies and the live adapter path have their own sizing and no gate, and `propose_trade` lets the model pick the algo id and a session-wide grant bypasses `Decision`/`RiskEngine`. Pre-trade checks are also duplicated: OTR `min_operations` defaults to 20 in `tantra-risk` but 25 in `tantra-exec-router`, with further copies for freeze limits, reduce-only and sizing.

**Done** (ADR [0008](../design/0008-shared-in-process-risk-gate.md))

| Item | Commit | Repo |
|---|---|---|
| Missing reference data fails closed (`FailClosed` default) — 0006 | `9bfb3c2` | tantra-risk |
| `ModifyOrder` runs the full gate — 0007 | `3408d9d` | tantra-risk |
| `SharedRiskEngine`, snapshot/`restore_restrictive`, `RiskStatus`, single OTR default — 0010 | `04f1962`, `7f8b576` | tantra-risk |
| `check_order_reducing` (attested reductions) | `c0b6534` | tantra-risk |
| `RiskGatedExecutor` over the shared engine; modify / bracket entry / stop widening gated; legacy routers deleted | `942df84` | tantra-exec |
| Risk actor off the ack path — 0030 | `0875db1`, `68e360e` | tantra-runtime |
| REST/chat/MCP share one engine; `/trading-state` is the engine kill switch; persisted snapshots (`RiskSnapshotStore`); `/health` risk | `a0504f1`, `6221dc3`, `afbb9e9` | tantra-runtime |
| Price-band + freeze-limit loader, FailClosed when bands exist, 15-min refresher — 0039 | `7b3fe61` | tantra-runtime |
| NSE price-band ingestion (`ingest-price-bands`, `reference/price_bands`) | `db8756a` | tantra-data |
| `PriceBandProjectionReader`, exact-Decimal freeze quantities | `d1a89e0` | tantra-market |
| `propose_trade` through closed `Decision` — 0012 | closed 2026-11-28 | tantra-agent |
| Scheduler has no default gate; `AutoApproveGate` test-only — 0019 (narrowed) | `38abb26` | tantra-agent |
| Live-order gate on `BaseRestAdapter` — 0011 | `5d2070e` | tantra-adapters |
| Native `tantra.risk.RiskEngine`, no auto-register, golden vectors — 0003/0006 (narrowed) | `fac0343` | tantra-ffi |
| `LiveContext` partial fills / events / cancel / resync, advisory bridges — 0009 (narrowed) | `c81cdba` | tantra-strategies |
| Duplicated sizing and helpers — 0011 | `7351573` | tantra-strategies |
| Bounded OTR windows and fail-closed capacity caps; gap 0008 closed | `65528a7`, `e2d360b` | tantra-risk |
| IST trading-day rollover, halt-cause split, per-algo daily loss, `session_day` snapshot — 0009 (items 1-4, 6) | `9029093`, `5afe48e` | tantra-risk |
| Alloc-free fast-path test, gated tracing, CI workflow (unrun) — 0015 (items 1-4) | `941f3e4` | tantra-risk |
| Audited `_by` APIs, `RiskGate`/`RiskControl`, observer — 0011 (additive) | `1e28fd1` | tantra-risk |
| `RiskLimits` bound, `RiskEngine(limits)` — 0003 | `b6de07d` | tantra-ffi |
| Risk golden order-rate and OTR cases — 0006 (risk part) | `2fbe46f` | tantra-ffi |

**Remaining**

| Tracker | Severity | What is left |
|---|---|---|
| [tantra-ffi 0003](../../tantra-ffi/docs/gaps/0003-python-risk-never-uses-native-engine.md) | high | Migrate the `tantra-examples` runner off `check_state` / `TradingState` / `RiskStage`, then retire those names and the `_native_attr` / `_POSITION_EPS` fallbacks (no Rust counterpart) |
| [tantra-ffi 0006](../../tantra-ffi/docs/gaps/0006-python-fallback-parity-vectors.md) | high | Non-risk parity (position, sizing, options, indicators, metrics, quant); freeze golden cases (blocked by tantra-risk 0016) |
| [tantra-strategies 0009](../../tantra-strategies/docs/gaps/0009-live-context-parity.md) | high | Resting stops, real order gateway (runtime 0055), host-driven fills, bridge simulator |
| [tantra-agent 0019](../../tantra-agent/docs/gaps/0019-fail-closed-approval-gate-and-clock.md) | medium | Clock reads in stores/memory |
| [tantra-runtime 0054](../../tantra-runtime/docs/gaps/0054-risk-reference-verification.md) | medium | Real NSE ingest + serve run, freeze-wins fixture, F&O dynamic band source, daily ingest scheduling |
| tantra-risk 0009 / 0011 / 0015 / 0016 | medium | 0009: unify cumulative vs windowed OTR; 0011: private fields and removal of unaudited resume (needs runtime, agent-mcp, ffi migrated first), stricter breach resume, `on_refusal` wiring; 0015: CI run, measured p99.99, route REST/actors to `check_order_fast`; 0016: `freeze_limits` string-key serde (0008 closed `e2d360b`) |
| [tantra-exec 0017](../../tantra-exec/docs/gaps/0017-slicer-freeze-catalog-duplicates-risk-gate.md) | medium | Slicer `FreezeLimitCatalog` duplicates the gate's `freeze_limits`; also unfiled: REST `orders.rs` lot/tick/collar rules and paper MIS |

## Why

Scenario: the exchange price-band feed is briefly empty at open; the engine skips the band check and an LLM-proposed order at a stale price goes out. Or an operator trips the kill switch on one process while a second `RiskEngine` instance keeps approving. Or a Python script calls the adapter directly and never meets the gate. Binding rules: `.agents/rules/security-and-secrets.md` and the Untrusted AI principle in `.agents/rules/coding-and-ddd.md` §1.4 (all AI output passes `RiskEngine` unconditionally).

## How to close it

1. `tantra-risk`: fail closed on missing reference data, full gate for `ModifyOrder`, single OTR default (0006, 0007). **Done.**
2. `tantra-risk`: shared, persisted state and kill switch; one engine per composition root (0010, ADR 0008). **Done.**
3. `tantra-runtime`: non-blocking ack (0030), reference-data loader (0039). **Done.** Remaining: verification (runtime 0054); duplicated freeze/OTR/sizing checks in the slicer (exec 0017), REST `orders.rs` and paper MIS.
4. `tantra-ffi`: native `RiskEngine` facade, no float fallback for the engine. **Done** (`fac0343`). Remaining: bind the other risk types (0003) and non-risk parity (0006).
5. `tantra-agent`: closed `Decision`, no model-chosen algo id (0012) **done**; approval gate fails closed (0019) **done**, clock reads remaining.
6. `tantra-adapters`: live orders refused by default (0011) **done**. `tantra-strategies`: LiveContext events and advisory bridges **done**; resting stops, real gateway, host fills remain (0009).
7. Golden vectors per check: risk module done; freeze and OTR cases remain.
8. `tantra-risk` 0008 / 0009 / 0011 / 0015 (separate slice).

**Verification**: negative tests per repo; `tantra-risk` CI `cargo test -p tantra-risk --profile prod`; parity pytest in `tantra-ffi`.

## Related

- Root plan [0021](../plans/0021-workspace-design-review-2026-11.md); overlaps 0019 P4.2 only for analytics, not risk checks.
- Other root gaps: 0010 (closed), 0012 (closed).
