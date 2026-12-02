# 0010 — End-to-end order idempotency and unknown-outcome handling

**Status**: open
**Filed**: 2026-11-23 — workspace design review (root plan 0021) · **Kind**: design-flaw · **Severity**: critical
**Plan**: [0021](../plans/0021-workspace-design-review-2026-11.md)

## What's stubbed or hardcoded

The original repo trackers are closed. Wire submission and no-blind-retry closed 2026-11-25 (`tantra-exec 0004`, `tantra-adapters 0008`); stream attribution and reconcile, ledger fill dedupe and strategy-side ids closed 2026-12-02 (`tantra-exec 0005`, `tantra-ledger 0017`, `tantra-strategies 0010`). Steps 1 and 7 are done (2026-12-02). Still open: the durable correlation store and live wiring (`tantra-runtime 0052`), the last item before this gap closes.

| Repo tracker | Severity | Status | What it covers |
|---|---|---|---|
| [tantra-exec 0004](../../tantra-exec/docs/gaps/README.md#closed-gaps) | critical | **closed (2026-11-25)** | `OrderTag` Base32 wire correlation, `BrokerError::OutcomeUnknown`, `find_by_client_order_id` reconciliation, no SOR failover/breaker trip on ambiguous outcome |
| [tantra-adapters 0008](../../tantra-adapters/docs/gaps/README.md#closed-gaps) | critical | **closed (2026-11-25)** | Fail-closed Base32 wire tag emission across 7 brokers, `idempotent=False` non-retry & no 401 replay on POST orders, `AmbiguousOrderError`, order-book tag reconciliation |
| [tantra-exec 0005](../../tantra-exec/docs/gaps/README.md#closed-gaps) | high | **closed (2026-12-02)** | `OrderCorrelationStore` port, `Unmatched` events instead of nil ids, `ReconcilingStream` order-book reconcile on start/reconnect, SOR ownership eviction + `rehydrate()` |
| [tantra-ledger 0017](../../tantra-ledger/docs/gaps/README.md#closed-gaps) | high | **closed (2026-12-02)** | `process_fill(&FillReport)` idempotent by `(client_order_id, fill_id)`, Decimal VWAP and fees |
| [tantra-strategies 0010](../../tantra-strategies/docs/gaps/README.md#closed-gaps) | high | **closed (2026-12-02)** | Deterministic UUIDv5 `client_order_id` on `OrderRequest`; duplicate submit is a no-op |
| [tantra-runtime 0052](../../tantra-runtime/docs/gaps/0052-durable-order-correlation-and-reconcile-wiring.md) | medium | open | Durable `OrderCorrelationStore`, live wiring of `ReconcilingStream` / `rehydrate`, persisted OMS fill ids |

## Why

Scenario: a strategy places an order, the broker accepts it but the response times out; the router fails over to a second path (or the Python transport retries the POST) and the order is submitted again. The position is now double the intended size, the risk gate saw one order, and when the broker later reports both fills the ledger books both with no way to tell them apart. After a process restart the in-memory id map is gone, so the surviving orders cannot be matched or cancelled. Related rules: `.agents/rules/security-and-secrets.md` §2.3 (unique idempotency keys) and the SEBI algo-tag requirement that every algo order be identifiable.

## How to close it

1. `tantra-core`: make `ClientOrderId` and `AlgoId` the only id types on `OrderRequest`/`FillReport` and add an exec id to `FillReport` (see `tantra-core/docs/plans/0006-design-review-2026-11.md` R3/R5). **Done 2026-12-02**: `tantra-core` `85d00dc` (UUID-backed `ClientOrderId` on `OrderRequest`/`OrderAck`/`FillReport`, `AlgoId` on `OrderRequest`/`FillReport`, `OrderRequest::new` + uuid `v4` removed, wire and `domain_schema.json` unchanged; `FillReport.fill_id` is the exec id); downstream migrations risk `6e056f6`, ledger `3ce12a8`, exec `47141d3`, agent `e97bb0e`, runtime `c9d7cd7`, ffi `222adc4` (market, ui unchanged).
2. `tantra-exec`: send the client order id (broker tag / idempotency header) from every executor; introduce an explicit `OutcomeUnknown` result; SOR must query by client id before failing over (`0004`, closed 2026-11-25).
3. `tantra-exec`: broker-id to client-id map and reconcile open orders on reconnect (`0005`, closed 2026-12-02); durable store and live wiring in `tantra-runtime` (0052).
4. `tantra-ledger`: dedupe fills by exec id before applying (`0017`, closed 2026-12-02; keyed `(client_order_id, fill_id)`).
5. `tantra-adapters`: add idempotency token and algo tag; never auto-retry POSTs; refresh on 401 without replaying order placement (`0008`, closed 2026-11-25).
6. `tantra-strategies`: carry a client order id on `OrderRequest`; generate it at the strategy boundary (`0010`, closed 2026-12-02).
7. Parity: shared golden order-lifecycle vectors (submit, timeout, retry, duplicate fill) run by `tantra-exec`, `tantra-ledger` and `tantra-adapters`. **Done 2026-12-02**: fixture `tantra-core/schema/golden/order_lifecycle_golden.json` (`287982c`), replayed by `tantra-ledger` `df80256`, `tantra-exec` `196482e`, `tantra-adapters` `4525795`.

**Verification**: negative tests in each repo (timeout then retry produces one broker order; duplicate fill leaves position unchanged); `tantra-exec` CI gate `cargo test -p tantra-exec-router --profile prod`; `pytest -q` in adapters/strategies.

## Related

- Root plan [0021](../plans/0021-workspace-design-review-2026-11.md); extends the adapter safeguards of 0019 P2.5.
- Other root gaps: [0013](0013-risk-gate-single-shared-fail-closed.md), [0017](0017-broker-integration-consolidation.md).
