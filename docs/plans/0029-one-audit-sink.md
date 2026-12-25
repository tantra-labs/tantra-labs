# 0029 — One audit sink over the hash-chained trails

**Status**: Ready for Implementation (2026-12-25)
**Scope**: plan [0027](0027-backlog-burn-down.md) step 19: `tantra-runtime` gap 0033 and root gap 0023. Repos: `tantra-exec` (provider), `tantra-runtime`.

## 0. Executive Summary & Objective

Two tamper-evident trails exist and nothing ties them together: the `tantra-exec-audit` journal (hash-chained, fsynced JSONL segments with retention and compaction) and the runtime `sebi_audit_ledger` table (`AuditLedger`, hash-chained rows, update and delete triggers). The engine's actors take the concrete `Arc<SqliteAuditLedger>`, no binary can verify either chain, and the auth audit file is plain NDJSON.

This plan adds one `AuditSink` port, implements it over both trails, sends every actor write through it, and gives the operator a verify and export command and a retention task.

## 1. Context & Gaps Covered

Checked against the code on 2026-12-25:

- `tantra-runtime-persistence/src/audit.rs`: `AuditLedger` (alias `SqliteAuditLedger`) with `record_order_attempt`, `record_risk_refusal`, `record_risk_breach_event(&RiskBreachEvent)`, `record_broker_ack`, `record_cancellation`, `record_modification`, `record_fill`, `record_estimated_fill`, `verify_chain`, `export_ndjson`. `RiskBreachEvent` lives in `tantra-runtime-persistence/src/messages.rs`.
- `tantra-runtime-engine/src/actors/{supervisor,execution,risk,portfolio,live}.rs` hold `Option<Arc<SqliteAuditLedger>>`; `execution.rs` keeps failed post-dispatch writes in a `PendingAudit` retry queue. Its cancellation record passes the placeholders `"default"` (client) and `"unknown"` (instrument).
- `tantra-exec-audit`: `AuditJournal` (`append`, `verify`, `records`, `compact_parquet_with_policy`, `prune_expired_compactions`, `RetentionPolicy::sebi_eight_year`), `AsyncAuditWriter`, the `tantra-audit-export` binary. Its `AuditEvent` covers order lifecycle only (`placed`, `modified`, `cancelled`, `rejected`, `filled`).
- `tantra-runtime-server/src/auth.rs` `AuditWriter`: a bounded thread writing NDJSON lines, not chained and not rotated.
- `PreparedServer::with_live_execution` is the only place live execution is composed (tests only so far; no broker is connected).

Gaps: runtime 0033 (whole), root 0023 items 2, 3 and part of 5. Root 0023 items 1 (a shared `AuditEntry` in `tantra-core` and a Python golden vector), 4 (risk and ledger emitting their own entries) and the shipping and anchoring parts of 5 stay in root 0023, on hold with the deployment plans 0022 and 0023 (plan 0027 §4).

## 2. Component Specifications & Phases

### Phase 1 — `tantra-exec`: the port and the journal sink

1. `tantra-exec-core::audit`: owned `AuditEvent` enum, one variant per ledger method above (`OrderAttempt`, `RiskRefusal`, `RiskBreach`, `BrokerAck`, `Cancellation`, `Modification`, `Fill`, `EstimatedFill`), carrying `tantra-core` types. `RiskBreachEvent` moves here; persistence re-exports it. The cancellation variant carries the real client id and instrument.
2. `#[async_trait] pub trait AuditSink: Send + Sync { async fn record(&self, event: &AuditEvent) -> Result<(), AuditSinkError>; }` with a typed `AuditSinkError` (`Unavailable`, `Rejected`, `Io`). `FanOutAuditSink` writes to every sink and returns the first error after trying all.
3. `tantra-exec-audit::JournalAuditSink` over `AsyncAuditWriter`: maps order events to the journal (`OrderAttempt` and `BrokerAck` to `placed`, `Modification` to `modified`, `Cancellation` to `cancelled`, `RiskRefusal` to `rejected`, `Fill` to `filled`). `RiskBreach` and `EstimatedFill` are not order records and are skipped on purpose (documented on the type).
4. Tests: mapping table, fan-out error order, a journal sink written then `verify()`d.

### Phase 2 — `tantra-runtime`: every actor through the port

1. `AuditLedger` implements `AuditSink`.
2. Supervisor, execution, risk, portfolio and live configuration take `Option<Arc<dyn AuditSink>>`; `PendingAudit` becomes `AuditEvent`. The cancellation record stops writing `"default"` and `"unknown"`.
3. `with_live_execution` fills a missing sink with an `AuditLedger` over the server database, fanned out to a `JournalAuditSink` when `server.audit.journal_dir` is set in `tantra.jsonc`.
4. Tests: an order placed, cancelled and filled through live execution lands in both trails; a reconciliation test compares the order events of the table with the journal; existing audit tests stay green.

### Phase 3 — verify, export and retention

1. A `tantra-audit` binary in `tantra-runtime-server`: `verify` (table chain, journal chain when given, and the auth audit file when given; exit 1 on a break, naming where), `export --format ndjson|csv` and `reconcile` (table against journal).
2. A server task (beside `retention.rs`) that verifies the table chain once a day and, when a journal directory is configured, compacts and prunes it under `RetentionPolicy::sebi_eight_year`; a broken chain logs an error and sets `tantra_audit_chain_ok` to 0 on `/metrics`.
3. The auth audit file is hash-chained (each line carries `prev_hash` and `hash`, using `tantra-exec-audit` hashing) and rotated by size, and flushed when the server drains (`serve_with_config`, gap 0022); `tantra-audit verify --auth-log` checks it.

**Verification**: per phase, clippy and the touched test binaries with `--profile prod`, `make prod` in each changed repo; tamper tests (edit a row, a journal byte, an auth line: verify fails); the full runtime and exec suites at the close of phase C (plan 0027).
