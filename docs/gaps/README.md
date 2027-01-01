# Gaps Index — `tantra-labs` (root)

Root-level gaps tracked per `.agents/rules/gap-tracking.md`. Each gap documents an individual
stub, duplicate, or missing feature at the workspace level. Gaps whose root cause lives in a
provider submodule are filed here for cross-repo visibility and cite the provider repo; the
provider repo's own `docs/gaps/README.md` is the implementation tracker.

## Open Gaps

| # | Title | Provider Repo / Scope | Filed |
|---|-------|-----------------------|-------|
| [0023](0023-tamper-evident-audit-trail-unification.md) | Tamper-evident audit trail unification for SEBI retention | `tantra-exec` (consumers: `tantra-runtime`, `tantra-risk`, `tantra-ledger`) | 2026-11-23 |
| [0028](0028-configuration-contract-and-legacy-env.md) | Configuration contract: central registry; legacy `HONBA_`/`QUANTCEPT_`/`VYAAPAAR_` env names | `tantra-core` (consumers: `tantra-agent`, `tantra-ui`, `tantra-ffi`, `tantra-exec`, `tantra-examples`, `tantra-adapters`, `tantra-data`, `tantra-ui-web`) | 2026-11-23 |
| [0034](0034-tantra-ui-wave4-manual-verification.md) | Pending verification: `tantra-ui` Wave 4 and plan 0026 Ph 5/6 manual checks (TUI terminal restore, approval queue, web build/smoke, runtime/ffi/docs gates) | `tantra-ui`, `tantra-ui-web`, `tantra-ffi`, `tantra-runtime`, `tantra-docs` | 2026-12-20 |
| [0035](0035-openapi-v2-anyvalue-and-wire-id-fragmentation.md) | OpenAPI v2 `AnyValue` schemas (89/130 ops), `null` PathItems, conflicting `API_VERSION`/`SCHEMA_VERSION`, and 3-way `InstrumentId` wire fragmentation (`root plan 0037`) | `tantra-core`, `tantra-runtime` (consumers: `ffi`, `agent`, `ui`, `ui-web`, `data`, `examples`, `docs`) | 2026-12-30 |
| [0036](0036-split-rust-python-broker-stacks-and-asymmetric-coverage.md) | Split Rust vs Python broker stacks, missing `tantra-exec-dhan` / `tantra-market-angelone`, Zerodha `NFO`/`CDS` mapping corruption, and un-audited L6 order paths (`root plan 0037`) | `tantra-core`, `tantra-exec`, `tantra-market`, `tantra-data`, `tantra-ffi`, `tantra-adapters` | 2026-12-30 |
| [0037](0037-static-saas-ui-stale-data-and-closed-broker-onboarding.md) | Static SaaS UI hardcoding & fake editors, startup-frozen stale market/index data (`niftyindices.com` strategy indices missing), calendar-blind SIPs, env-only broker credentials, and missing broker/CAS/CSV portfolio import (`root plan 0038`) | `tantra-core`, `tantra-data`, `tantra-ledger`, `tantra-exec`, `tantra-runtime`, `tantra-ffi`, `tantra-adapters`, `tantra-ui-web`, `tantra-ui` | 2027-01-01 |

## Closed Gaps

Closed and merged gaps are not listed here. Their records (closing commits, follow-ups) live in git history: `git log -p -- docs/gaps/README.md`. Numbers used so far, never reused: 0001, 0002, 0003, 0004, 0005, 0006, 0007, 0008, 0009, 0010, 0011, 0012, 0013, 0014, 0015, 0016, 0017, 0018, 0019, 0020, 0021, 0022, 0024, 0025, 0026, 0027, 0029, 0030, 0031, 0032, 0033.

## Related

- [`docs/plans/README.md`](../plans/README.md) — active plans.
- [`docs/design/0001-crate-topology-audit-and-target.md`](../design/0001-crate-topology-audit-and-target.md)
  — full audit and target arrangement (incl. the pinned facade convention, §4.2).
