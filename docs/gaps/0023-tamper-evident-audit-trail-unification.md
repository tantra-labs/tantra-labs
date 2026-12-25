# 0023 — Tamper-evident audit trail unification (exec WAL, runtime audit ledger, risk refusals)

**Status**: partial — on hold for deployment-level remainder (items 2, 3, and local verify/retention part of 5 closed 2026-12-25 via root plan 0029 / plan 0027 step 19: `tantra-exec` `06276e3` + `tantra-runtime` gap 0033 closed; items 1, 4, and off-host shipping/anchoring in 5 remain on hold with deployment plans 0022 and 0023)
**Filed**: 2026-11-23 — workspace design review (root plan 0021) · **Kind**: duplication · **Severity**: high
**Plan**: [0021](../plans/README.md#implemented-plans)

## What's stubbed or hardcoded

Two audit trails exist and only one is tamper-evident; risk refusals and operator actions feed neither reliably.

- `tantra-exec/crates/tantra-exec-audit/src/{hash_chain,journal,entry}.rs`: fsynced hash-chained JSONL segments,
  but the hash does not bind order fields, a torn tail blocks reopen, there is no directory lock, no shipping and no
  retention policy, and it is not wired into any runtime.
- `tantra-runtime-persistence/src/{audit,decisions}.rs`: SQLite-only SEBI audit ledger outside migrations,
  schema-divergent from the WAL, rows editable without detection.
- Operator journal and auth audit are plain NDJSON (not hash-chained); LLM replay WAL is a third, separate chain.
- Ledger aggregates have no event log or snapshots, so there is no canonical event to export; `RiskEngine` state is
  all `pub` and resume has no authorisation or audit record.

| Repo tracker / evidence | Severity | What it covers |
|---|---|---|
| [exec 0009](../../tantra-exec/docs/gaps/README.md#closed-gaps) | high | WAL hash does not bind order fields; torn tail; not wired |
| [runtime 0033 (closed 2026-12-25)](../../tantra-runtime/docs/gaps/README.md#closed-gaps) | high | `AuditSink` port, `JournalAuditSink`, fan-out in live execution, `tantra-audit` CLI, daily verify/compaction task, and hash-chained auth audit log landed (root plan 0029) |
| [runtime 0025 (closed 2026-12-25)](../../tantra-runtime/docs/gaps/README.md#closed-gaps) | medium | Sync file/NDJSON/audit I/O in async paths |
| [ledger 0019 (closed)](../../tantra-ledger/docs/gaps/README.md#closed-gaps) | high | No event log or snapshots to audit |
| risk 0011 (closed 2026-12-22) | medium | Fields private; resume and registry changes return a `StateChange` and reach the observer; runtime only logs them (this gap) |

## Why

- SEBI expects algo order records to be retained and verifiable; verify the current circular for retention periods.
  A DB row that can be edited undetected, or a WAL that cannot be reopened after a crash, fails that purpose.
- Audit answers ("who halted, who resumed, which order, which risk verdict") require one chain, not three.
- Blocking audit writes inside async handlers breach `.agents/rules/scalability-and-concurrency.md` §2.

## How to close it

1. `tantra-core` (owner of the type): define a shared `AuditEntry` with typed kinds (order, risk refusal,
   operator action, approval decision) and a canonical serialisation to hash.
2. `tantra-exec`: fix the WAL (hash binds all order fields, tolerate torn tail, dir lock, rotation and a ship hook);
   expose it as a sink trait.
3. `tantra-runtime`: persistence sink stores chain-linked entries (hash column, verify job) through migrations;
   buffered async writer replaces sync I/O; wire the WAL into the composition root.
4. `tantra-risk`/`tantra-ledger`: emit audit entries for refusals, halts, resumes and fills with explicit timestamps.
5. Ops: periodic anchor hash, ship segments to write-once storage, retention window set from the verified circular;
   `tantra-exec-audit verify` run on a schedule.

**Verification**: tamper-detection tests (edit one row or byte, verify fails); crash-recovery test for the torn
tail; golden vector for entry serialisation shared by Rust and any Python reader; `make check`, `make prod`.

## Related

- Root plan [0022](../plans/0022-future-deployment-architecture.md) (retention and shipping at deployment level).
- [0013](README.md#closed-gaps) (risk state sharing) and [0027](0027-live-broker-session-gateway-and-static-egress.md).
- Exec plan [0004](../../tantra-exec/docs/plans/0004-design-review-2026-11.md).
