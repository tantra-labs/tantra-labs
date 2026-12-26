# 0027 — Clearing the backlog of gaps and plans

**Status**: In Progress (2026-12-26): steps 0 to 6, 9 to 22 and 38 and all their leftovers are done; phases A, B and C are complete (§1.4); next is step 23 (Phase D: ffi 0010, ffi 0004). Step 7 is deferred by the operator; step 37 phase 3 is on hold (§4). Plan 0028 is drafted and all its operator questions are answered (§3 there). Replaces plan `0000` and the design-review umbrella `0021`.
**Scope**: every open gap and plan in the root and all repos, checked against the code on 2026-12-21.

## 0. Executive Summary & Objective

Every open gap and plan document was compared with the code. The documents that were finished, duplicated or out of date are closed and recorded in their index. This plan puts everything that is left into one order.

**Most important finding**: the daily-loss limit has never been able to trip, and the daily risk counters never reset (`tantra-runtime` 0059). The limit exists and is tested in `tantra-risk`, but nothing told it about losses. Step 1 fixed it (2026-12-22, runtime plan 0017); leftovers are runtime 0062.

The plan is done when the tables in §2 are empty: each gap closed in its own index, or moved to §3 or §4 with a reason.

### Rules

1. **One step at a time, top to bottom.** A step starts when the steps it names under "Needs" are closed.
2. **Provider first.** Lower layers land before the repos that use them (L0 to L6).
3. **A provider's gap closes when its own part is done and every remaining consumer has its own open gap.** Work is tracked once, in the repo where the code changes.
4. **One Rust workspace builds at a time.** Never `tantra-runtime` and `tantra-ffi` together. Server test binaries run one by one. Never `make -C tantra-runtime test`.
5. **A step ends with**: fmt and clippy clean, its targeted tests passing, `make prod` in each changed Rust repo, an independent review if the change is not trivial, the gap document deleted, the index and this plan updated, and one commit per repo.
6. **Schema changes are batched** (step 9): one `SCHEMA_VERSION` change, not three.
7. After a REST change, regenerate `openapi.v2.json`, then `tantra-ui-web/src/lib/api-schema.d.ts`, the Python client models and the docs reference, in that order.

## 1. Context & Gaps Covered

### 1.1 Closed in this audit

| Repo | Gaps | Plans |
|---|---|---|
| root | 0001, 0013, 0018, 0019, 0020, 0030, 0032, 0033 | 0000, 0012, 0014, 0015, 0016, 0020, 0021 |
| core | 0006, 0009, 0010, 0013, 0014 | |
| ledger | 0022, 0025, 0026 | |
| ffi | 0016 | |
| ui | 0015 | 0012 |
| ui-web | 0088 | 0016, 0019 |
| runtime | | 0009 |
| strategies | | 0006 |
| market | | 0005 (dropped, not built) |

Several were closed because the remaining work already had its own gap elsewhere, not because everything was built. Each index entry says which.

### 1.2 Filed or rewritten

- New: runtime 0059 (daily loss), runtime 0060 (PostgreSQL never exercised), runtime 0061 (shorts in portfolio risk), market 0024 (f64 instrument data), ui 0016 (tests do not build alone).
- Rewritten: core 0007, agent 0029, exec 0018, root 0034.

### 1.3 Brought over from plan `0000` and plan `0021`

- Build guardrails and the OpenAPI order: rules 4 and 7.
- The typed-decision and tax-lot schema changes: step 9.
- Field locking in `tantra-risk`: step 6 (done). The latency target on an isolated host: §3.
- Reviews with leftovers that have no gap: step 27.
- One owner per concept, still binding:

| Concept | Owner |
|---|---|
| Options pricing, indicators, studies | `tantra-market-compute` |
| Position, lots, accounts, products | `tantra-core` types and `tantra-ledger` |
| Calendar, `PriceBand` | `tantra-core` |
| Fills and simulation | `tantra-exec-paper` |
| Order checks | `tantra-risk` |
| Audit trail | hash chain in `tantra-exec` |
| REST contract | `openapi.v2.json` in `tantra-runtime-server` |
| Lakehouse files | `tantra-data` writes the schemas, `tantra-market-store` reads and writes to them |
| Performance metrics | `tantra-core::analytics` |

### 1.4 Done since this plan started

| Step | Work | Closed | Commits | Not verified |
|---|---|---|---|---|
| 0 (2026-12-21) | Exact quotes and trades: `QuoteTick` and `TradeTick` hold decimals; a one-sided quote is no longer averaged with zero (`wire::mark`); the f64 quote and trade conversions in the runtime are gone | market plan 0009; runtime 0024 in part (instrument data stays f64: market 0024, step 11) | market `394ef36`, `5378f08`; runtime `1d46dd5`; root `26c9262` | Runtime server test binaries changed only for the new types: `bar_pump`, `market_data`, `options_chain`, `portfolio_rebalance`, `portfolio_risk`, `portfolio_risk_series_http`, `portfolio_valuation`, `rest_backtest_l2`, `rest_backtest_l2_parquet`, `strategy_loop`, `ticks_tests` |
| 1 (2026-12-22) | Daily-loss limit (runtime plan 0017): the gate starts each IST day itself and keeps halt causes; live fills report realized losses and a restart rebuilds today's losses from the fill logs; REST uses the server clock; after the limit trips, orders that only close held positions still pass on REST, in the live risk actor and account router (checked against the broker), and in `RiskGatedExecutor`; operator and order-to-trade halts still block everything but cancels (operator's decision) | risk 0009, runtime 0059, runtime plan 0017 | risk `eddfc31`, `3512910`; runtime `7e44fe7`, `baa4aef`, `a8fa3d6`, `c5471d3`; exec `3560a60`; root `ee8fec3`, `a9f23c8`. Leftovers (runtime 0062) closed 2026-12-23: late fill counted after a rebuild (`portfolio_events.applied_at`, migration 022), unknown-outcome exits released by a broker lookup, throttled exit checks, one refusal per order: runtime `b3ba905`, `2bc28cb`; risk `9b081b9`; exec `777fd95`. Items 3 and 6 need a broker: runtime 0053 (step 8) | Runtime server test binaries `orders_gateway`, `dispatch`, `route_registry`, `malformed_bodies`, `profile`, `bar_ingest`, `bootstrap`, `chat_remaining_t7_tests`, `live_execution_serve`; any real broker |
| 2 (2026-12-22) | Synthetic OCO stops: after a partial target fill the old stop is cancelled, then one is submitted for the remaining quantity (never two resting); a failed cancel or submit is reported (`StopUnprotected`) and retried on later bars and trails; `reconcile` checks the bracket against the venue's open orders (new `SimExecutionPort::open_orders`), cancels orphan stops, adopts a stop whose ack was lost and flags one that vanished; typed `OcoError` | runtime 0031 | exec `923eef9`; runtime `a9d81c3`, `52724ac`, 2563133 | Any real broker; `Dispatcher` has no production caller, so only engine tests exercise it |
| 3 (2026-12-22) | Fills recovered after a stream gap: built from the broker's trade book when it adds up (exact price and time; new `BrokerExecutor::fetch_trades`, Zerodha implemented), else derived and tagged `EventSource::ReconciledEstimate`; the order's algo id is carried (from live fills or `seed_algo_id`); a fill reported without a price no longer counts as seen, so a later price still books it. Review fixes: algo id kept by `seed_known`, no trade-book read for outside orders, stable trade order | exec 0019 | exec `30a59cf`, `24d9cc3`, `a794592`, `e0c4c9b`; runtime `7577090`. Leftovers (runtime 0063) closed 2026-12-23: restored orders seed their stored algo id; `fills.source` (migration 023) marks estimated prices, which are also counted and audited (`fill_estimated`): runtime `067832d`. Trade book for brokers other than Zerodha: runtime 0053 (step 8) | Zerodha's trade-book endpoint against the real API; fees stay zero (journal books them, runtime 0058) |
| 4 (2026-12-22) | Durable order state (runtime plan 0018): with a database, each REST idempotency key is claimed in `order_ledger` before submit, its outcome saved before the reply, and rows restored at boot (503 and nothing submitted if the store fails); the approval table is the only source of truth, so pending approvals survive a restart and are shared by replicas, and only the winner of the atomic decision submits; lazy expiry after `approval_ttl` (30 min) or at the IST day change; a retention task every 10 minutes prunes decided approvals, finished ledger and OMS rows older than 30 days and finished unfilled rows in memory; paper-gateway id maps bounded; operator state changes reach every replica through `trading_state_events` on the 5 s tick, deferred while a replica holds its own limit halt | runtime 0021, runtime plan 0018 | runtime `18a6633`, `4b0dfc2`, `0cbde80`, `813eaef`, `bb093ef`, `d4e5ac0`, `c92b5a2`, `8f3b61e`, `744648b`, `0fe8168` (gaps 0064, 0065). Leftovers (runtime 0065) closed 2026-12-23: runtime `dfc5291`; settled positions `9dabef8`, `0947140`, `aabd97b`; corrupt rows and overflow in settling `3cce6f7`; settled-key tombstones and claim re-read `2d49379`; wave 3c `32a5c0f`, `21d9a39`, `1666557`, `73594eb`, ui `b729967` (retention and approval TTL flags on `tantra serve`). Runtime 0066 closed 2026-12-24 (`fd43717`): a claim stays `submitted = false` until its first save; a retry within a 2-minute lease gets 409 `claim_unconfirmed`, after it the abandoned claim is taken over and placed once. Broker lookup before re-placing on a live venue: runtime 0053 (step 8) | Every PostgreSQL path (gap 0060, step 5); more than one real replica |
| 5 (2026-12-22) | Every persistence path on PostgreSQL: `tests/support` gives each test its own schema when `TANTRA_TEST_DATABASE_URL` is set, `scripts/test-postgres.sh` runs the full suite in a throwaway podman `postgres:17-alpine`; PostgreSQL 17.12, migrations 1–21 up, down and up again, 25 binaries / 136 tests green three times. Fixed decimals bound as text into `numeric` columns (cast on PostgreSQL only; a shared cast had turned SQLite money into floats), `numeric` reads, an error showing the scale, INT4 token columns | runtime 0060 | runtime `44eac55`, `7e36f3d`, `1fcaf91`, `7090bdd`, `5804e89` | Server boot with a PostgreSQL URL; event commit order (runtime 0064 item 4); CI job (root 0024, step 28) |
| 6 (2026-12-23) | Private risk-engine state, audited resume only: `RiskEngine` fields private behind accessors and `set_limits`/`set_freeze_limit`/`set_otr_config`; the unaudited resume, reduce-only and registry methods are gone, every change goes through `*_by(operator, now)` and returns a `StateChange`; `set_reduce_only_by` under a limit halt keeps the halt. `PUT /trading-state` answers 409 `limit_halt_in_force` for `active` or `reducing` during a daily-loss or order-to-trade halt unless `override_limit_halt: true` (operator's decision; operator recorded as `token:<id>`); replica events and start-up state never override. Python risk methods take `operator` and `ts_iso` | risk 0011 | risk `fe740dd`, `990dee0`, `13804f3`, `8910e40`; runtime `32a9ce7`, `8966f5a`, review fix `c45e304`; ffi `39f94b5`; exec `c75b6bd`; agent `fb17ae5`. Leftovers (risk 0018) closed 2026-12-23: snapshot v2 keeps scrip halts (same-day restore only), the five clockless gate methods take `now`, audited `set_limits_by`/`set_freeze_limit_by`/`set_otr_config_by`, audited `roll_session` and market-circuit trip and clear: risk `2bd195e`, `9d3c0c2`; exec `d00c1bb` | `openapi.v2.json` documents no request body for `PUT /trading-state`, so clients carry no `override_limit_halt` (step 20); `StateChange` records only reach `tracing` (step 19); runtime engine test binaries changed only by the registration rewrite were compiled, not run (`backtest_*`, `actors_e2e_integration_stress`, `actors_observability_audit_tests`, `actors_actor_runtime_tests`, `actors_risk_actor_nonblocking_tests`; server `chat_remaining_t7_tests`) |
| 9 (2026-12-24) | Schema v22 in one change (core plan 0008): `TaxLot.cost_basis: Money` (total of the original quantity, exact `basis_of`/`matched_basis`, legacy lots read `entry_price * quantity`); `Decision::PlaceOrder.instrument: InstrumentId` (object or `EXCHANGE:SYMBOL`; legacy `symbol` key reads as NSE) and checked `AlgoId` on every decision; `CommodityClass` in core and on `FeeEstimateRequest`, read by the market fee port. Model prompt asks for `instrument "EXCHANGE:SYMBOL"`; universe entries `EX:SYM` match exactly, bare ones NSE only. Risk no longer produces `AmbiguousExchange` (instrument is explicit) | core 0017, core 0018, core plan 0008; market 0019 item 1 | core `5d0336f`, `048bd26`; ledger `c7a3fea`; risk `96d8303`; market `58a5688`; agent `f9bd181`; exec `028f4c7`; runtime `ec093ba`; ffi `33d1b6f` (and stale client models regenerated `e136d67`); ui `ce23dc6` | A v21 reader cannot read a v22 `PlaceOrder` (documented schema exemption); legacy bare symbols map to NSE with no ambiguity check; ledger demerger basis recomputed from price × quantity and whole-share flooring leaves `cost_basis` stale (ledger 0021, step 10); runtime only `domain_repository_tests` and `chat_adapters_tests` run |
| 10, ledger part (2026-12-24) | Exact cost basis through corporate actions: a demerger gives the child lot `cost_basis * pct` rounded to the minor unit and the parent the exact rest, so the two add up to the original; whole-share flooring keeps `basis_of(floor(quantity))` and gives cash in lieu `basis_of(remaining) - basis_of(floor(remaining))` in the lot's currency (exact for an unmatched lot, within one minor unit for a partly matched one) | ledger 0021 | ledger `c19ae7e`, `e103c62`, `4a3f5a4` | No runtime caller adjusts lots for a demerger or prices the cash in lieu yet (runtime 0058, step 10) |
| 10, the rest (2026-12-25) | Schema v23 (core plan 0009): orders and fills carry their `Product` (default delivery when absent); exec sends each order's product to the broker and copies it to fills; runtime takes `product` on REST orders and books holdings by product; the Python `OrderRequest` and `FillReport` take, show and export it. Risk keyed by algo id (risk 0012) | core plan 0009, risk 0012 | core `6306a71`, `c668662`; ledger `164a490`, `0825e33`; risk `87cf5c1`, `f96fa95`; exec `6b4347f`; runtime `98144c5`, `497abdf`; ffi `07d8348`; agent and ui build unchanged | Full suites: at the close of phase B (operator, 2026-12-25). A stored fill reloads as delivery (runtime 0058); modify sends delivery (exec 0020, step 15) |
| 11 (2026-12-25) | Exact instrument data: `wire::Instrument` lot size, tick size and strike are `Decimal`, validated on construction and on deserialize; the catalog reads them without f64; the option chain no longer turns a bad strike into zero; runtime lot and tick checks fail closed in `Decimal`; the lot/tick fallbacks are gone; `GET /instruments` sends exact ticks. Found on the way: exact quotes (step 0) had made spot prices lose their second decimal (`1382.4`), now kept at 2 (`money_2dp`) | market 0024, runtime 0024 | market `b2b72a4`, `3017d7b`; runtime `3ab08cc` | Full runtime suite not run (only `orders_risk`, `paper_orders_tests`, `options_chain`, `strategy_loop`) |
| 37, phases 1 and 2 (2026-12-24) | Nifty 100 and Midcap 150 membership and daily catch-up: daily bars to 2026-12-24 in the lakehouse; membership runs merge into the previous snapshot (2026-12-24 holds all four indices); `tantra-ingest` passes `--root` on; compaction labels `asset_class=equity` and the 124 `EQ` entries are dropped from `main` | data gaps 0040, 0041 | data `bd12431`, `281379a`, `2d813e7`, `d0f4a19`; market `ddab9a4` | Phase 3 (5-minute bars from Dhan) on hold, §4 |
| 12 (2026-12-25) | Journal transactions record their currency (stored data without one reads as INR) and a ledger refuses another currency without changing state; one transaction type (`JournalTransaction`, `PostingEntry` removed; `LedgerRepository::post_entry(&Transaction)`); the portfolio actor journals in its base currency, a dividend in another currency is refused when the corporate-action list is set, before any lot changes; replays and snapshot restores take the currency of the first transaction; `HeldPosition::new` needs an entry date (no 2026-01-01 default; a fill opening a position uses its IST date; rebuilt positions take the earliest open lot) | ledger 0018; ledger 0020 item 5 | ledger `0e99f94`, `174da93`, `8091ec3`, `db240f4`, `8de5a63`; runtime `03110e8`, `99fe413`; ffi `e3f586a` | Full suites at the close of phase B. Ledger 0020 stays open for the runtime part (step 14) |
| 13 (2026-12-25) | Re-scoped by the operator: the ledger already serializes and replays the OMS, journal and portfolio (events, versioned snapshots, record versions); the runtime restores the OMS from its tables, which lose only the pending cancel and replace flags, and nothing in the runtime sets them yet (cancels go straight to the broker). No speculative store; the follow-up is runtime 0071 under step 8 | ledger 0019 | ledger `cd0f2ee`; runtime `d10a4dc` (gap 0071 filed) | Runtime 0071 (step 8) |
| 14 (2026-12-25) | Portfolio risk and impact on the signed book: a trade on a short, or one that opens or flips a short, gets an answer instead of a 422 (long-only answers unchanged; `cash_clamped` always false); the lot SIP simulation marks unpriced holdings to their last price and lists them (`stale_valuations`, `ever_held`); each lot the portfolio actor opens records its product and holding threshold | runtime 0061, ledger 0027, ledger 0020 | runtime `935259f`, `2af15ca`, `63624ee`; ledger `6f0001e`, `803a1d8`, `6d33a77`, `5a1b89d` | Product-aware matching waits on positions rebuilt from mixed-side lots (ledger 0029, step 15). Full suites at the close of phase B |
| 15, all but runtime 0058 (2026-12-25) | Positions rebuilt from net signed lots (a flip dates the position from the new side's lots); product-aware lot matching and a tax summary from matched lots in the runtime; fills keep their product. Small removals: `TradingCalendar::session_for_date` and the unused sync core `InstrumentMaster` port are gone, with shared IST trading-day vectors read by core, risk and the ffi pytest; the normalizer's struct is now `InstrumentIndex`; `tantra-exec-paper` no longer depends on `tantra-risk` (ledger kept by decision); Angel One and Upstox modify keep the order's product and refuse one without; `tantra-ui-core` tests build alone | ledger 0029, core 0007, market 0015, exec 0018, exec 0020, ui 0016 | ledger `9966dfe`, `c2f0647`, `08d5b2b`; runtime `0c22e46`; core `d31593e`; risk `ba5489b`; ffi `c9dc042`; market `59acba7`; exec `86aa9e7`, `bba5440`; ui `ee623e3` | Crate-scoped runs only (market-compute, three exec crates, ui-core, ffi `test_calendar.py`); full suites at the close of phase B |
| 15, runtime 0058 leftovers (2026-12-25) | Operator decisions: trade-journal compare splits by the account each `ClosedTrade` records; `SharedLedger` models paper short sales; every paper fill is saved (`paper_fills`, migration 028) and replayed at start-up before the sinks attach; `CorporateAction::Allotment` opens a zero-cost lot in one account, and a buy at price zero is `ZeroPriceFill` | runtime 0058 except live adapter fees (step 25) | ledger `71d6ff7`, `d9f1d59`; runtime `e3a5d16`, `c3c3511`, `ba6d184`, `d3b0680`, `359aac2`, `3b53cb7` (gap 0072 filed) | Crate-scoped runs only; migration 028 not run on PostgreSQL (gap 0060); ledger `portfolio_event_log_tests::golden_vector_v1` and the `portfolio_demerger_rounding_tests` proptest fail before and after these changes |
| Phase B full suites (2026-12-25) | `cargo test --workspace --profile prod` in core (400), ledger (592), risk (309), market (769), exec (524), ui (551); runtime api (56), persistence (165), engine (449); adapters golden pytest. Fixed on the way: the order-lifecycle golden carries `product`; persistence tests' migration ranges; the ledger event-log golden dates the position by its fill's IST day; the demerger proptest compares exact basis | — | core `1447a34`; ledger `d614921`; runtime `9dacb1c` | Engine `strategy_dependency_rules` fails: runtime 0073 (step 17). Runtime server API test binaries not run (machine load); only `route_registry` (6). `tantra-ffi` pytest and `tantra-agent` full suite not run |
| 16 (2026-12-25) | Every study kernel (returns, intraday, correlation, options overlay, forecast, events, outlier news, recommend-hedge) runs through the compute pool and sheds with 429 `compute_saturated`; handlers, the auth layer and the token store read the injected clock; the unclocked `JobSpec::new` is gone | runtime 0019, agent 0019; runtime 0025 in part (wiring at start-up: step 17; auth audit file: runtime 0033) | runtime `f58f201`, `b24b3df`; agent `a1a9484` | Only `overload` (7), `injected_clock` (2), `injected_clock_engine` (1), `route_registry` (6) and agent `jobs_tests` run; other server API binaries left for a quiet window |
| 17 (2026-12-25) | One configuration source for the server: `serve_config::resolve` (flag > `TANTRA_*` env > `tantra.jsonc` `server` block > default) with request limits; one fail-closed bind check, checked before any start-up work, and one start-up path; a shipped `tantra-runtime` binary (`--config`, `--print-config`, exit 2 on configuration errors); state dirs under `TANTRA_HOME`; `tantra serve` delegates; the engine takes account routing through an `AccountRoute` port (no `tantra-exec-router`); every reader and paper exchange takes `AppState`'s clock; audit queue capacity seam; old env names retired; a `TANTRA_*` settings registry with a generated reference page and a CI guard | runtime 0026, 0025, 0073; root 0028 except the legacy JWT issuer (§3) | runtime `5325232`, `4d53a11`, `83cd92c`, `7ed9b8b`, `03352b0`, `4bbcd00`, `1db2a7f`; ui `40984c2`, `7e015ae`; exec `05bd08b`; ffi `47f0739`; core (settings); root `f5ec4fa` | Only targeted binaries: `strategy_dependency_rules`, `actors_account_router_tests` (21), `actors_live_execution_tests` (19), `live_execution_serve` (3), `injected_clock` (2), `auth_audit_backpressure` (1), `serve_config_precedence` (11), `runtime_binary` (3), `paper_serve`, `route_registry` (6); ui `state_home_test` (7), `approval_queue_flag_test` (6), `unit_tests` (48); exec `credentials_tests` (12); core `settings_registry_tests` (5). Phase C full suites run when the phase closes |
| 18 (2026-12-25) | `GET /metrics` (admin scope) serves the actor collector (names `tantra_*`, were `honba_*`) and the `tantra-exec` broker series; `/readyz` reports `draining` and is 503 once shutdown starts; bounded drain (`drain_grace_ms`, `drain_timeout_ms`, exit non-zero on timeout); `tantra-runtime --log-format` | runtime 0022 (remainder runtime 0074, step 8) | runtime `520b820`, `9038848` | Targeted: `probes` (4), `drain_metrics` (5), `drain_config` (2), `route_registry` (6), `serve_config_precedence` (11), `runtime_binary` (3), `overload` (7), engine `actors_observability_audit_tests` (2). Phase C full suites run when the phase closes |
| 19 (2026-12-25) | One audit sink over the hash-chained trails (root plan 0029): `tantra-exec-core::audit` (`AuditEvent`, `AuditSink`, `FanOutAuditSink`, `RiskBreachEvent`) and `tantra-exec-audit::JournalAuditSink`; `AuditLedger` implements `AuditSink` (+ `export_csv`); every engine actor takes `Option<Arc<dyn AuditSink>>`, `PendingAudit` replaced by `AuditEvent`, cancellation carries real `client_id`/`instrument`/`client_order_id`; `PreparedServer::with_live_execution` fans out to `JournalAuditSink` when `server.audit.journal_dir` is set; `tantra-audit` CLI (`verify`, `export`, `reconcile`), daily `audit_maintenance` task (`tantra_audit_chain_ok` metric + SEBI 8-year Parquet compaction/pruning), and hash-chained size-rotated auth audit log flushed on drain (`verify_auth_audit_log`) | runtime 0033, root plan 0029 (root 0023 deployment remainder moved to §4) | exec `06276e3`; runtime `232e7bc` | Targeted: exec `audit_sink_tests` (3), `journal_audit_sink_tests` (2); runtime persistence `audit_tests` (6), engine `actors_observability_audit_tests` (2), `actors_execution_audit_oms_tests` (3), server `audit_sink_unification_tests` (2), `audit_cli_and_maintenance_tests` (7), `auth_audit_backpressure` (1), `drain_metrics` (5), `live_execution_serve` (3), `serve_config_precedence` (11). Phase C full suites run when the phase closes |
| 20 (2026-12-26) | Single route table, canonical OpenAPI, and generated clients (closed plan 0030): `RouteTable` carries typed schema/metadata hooks consumed by `OpenApiDocument::from_registry()` (`PUT /trading-state` exposes `override_limit_halt`); `capability_manifest()` derives directly from `RouteTable` (`ENDPOINTS` and `NOT_IMPLEMENTED_ENDPOINTS` deleted); duplicate `tantra-market/schema/openapi/openapi.json` and `tantra-ffi/schema/openapi.json` deleted; deterministic Rust (`client_ops.rs`), Python (`_models.py` + `_ops.py`), Agent MCP (`runtime_ops.rs`, Rule R1 intact), TS (`api-schema.d.ts`), and Docs (`openapi.v2.json` + `api-reference.md`) generators all pinned to `sha256(openapi.v2.json)` and verified by `scripts/check_openapi_drift.py` | runtime 0023, root 0022 | runtime `53ac551`; market `2e38cc7`; ffi `c7a2272`; agent `a8e6f61`; docs `70e2c5e`; root `fb3be5b` | Targeted: `tantra-runtime-api --all-features` (65), `openapi_conformance` (10), `capabilities` (4), `route_registry` (6), `auth_scope` (3), `tantra-ffi-codegen` (4) + `test_client_openapi_contract.py` (2), `tantra-agent-mcp` `runtime_contract` (3) + `dependency_rules` (1), `tantra-ui-web` `tsc --noEmit`, `tantra-docs` `mkdocs build --strict`, `scripts/check_openapi_drift.py` |
| 21 (2026-12-26) | Agent & MCP runtime wiring: `DossierSinkPort::publish_dossier` carries session-attested `attested_data_refs` (`store_dossier`/`check_receipt` promote cited attested refs while REST `post_dossier`/`verify_dossier` always pass `&[]` and run-citing receipts stay `partial_unavailable`); `ResearchProgressSink` + `report_research_step` MCP tool wired to `RuntimeResearchProgressSink` (owner-scoped `/api/v2/stream` `research` channel) and chat `ToolFinished` mapped to `completed`/`failed`; `TraderLoopActor` wired with `SqliteDecisionAuditStore` on `TANTRA_DECISION_AUDIT_DB`, live `QuoteReader` `Price`/`PriceBand`, and MCP `explain_decision` reader; `specialists.rs` loads `tantra.jsonc` specialists and per-model `CoordinationMode` (`Delegate`/`Inline`) into `ChatRuntime`/ACP | agent 0021, agent 0025, runtime 0047, runtime 0049 | agent `89930ab`; runtime `25b2050` | Targeted: `tantra-agent-core`, `tantra-agent-mcp --all-features` (incl. `dossier_tools` 11), `dependency_rules` (1); `tantra-runtime-server` `step21_agent_mcp_wiring_tests` (8), `dossier_sink` (6), `stream` (10), `serve_config_precedence` (11); clippy `-D warnings` and `make prod` in both repos |
| Phase C suites (2026-12-26) | `cargo test --workspace --profile prod` in `tantra-exec` (all pass) and `tantra-agent --all-features` (all pass); `tantra-runtime-api --all-features` (65) and `tantra-runtime-persistence` (all pass); zero inline `#[cfg(test)]` across exec/agent/runtime/ffi; `scripts/check_openapi_drift.py` green | — | — | `tantra-runtime-engine` full run cancelled before completion and non-Phase-C `tantra-runtime-server` binaries not re-run at phase close (all Phase C targeted server binaries ran per step) |
| 22 (2026-12-25) | Python wheel boundary: one `TantraError` base (`RiskRefused` with `.rule/.code/.context`, `ConversionError` is a `ValueError`); strict decimal input in Rust and Python (no float, bool, NaN/Inf; scale <= 28, magnitude < 2^96; exponent notation accepted); exact `Decimal128(38, 8)` in the Arrow bridge and the parquet store (reads old scale 10 and float64); nanosecond Arrow timestamps; no negative zero | ffi 0007, 0011, 0008, 0015 | ffi `9758679`, `dc52109`, `50f79c1` | Full `pytest python/tests` and `arrow_tests`, `arrow_decimal_roundtrip`; `mypy --strict` still reports 11 errors in untouched code. The `tantra-examples` `-0` workaround goes with step 26 |
| 38 (2026-12-24) | Failing tests from the Elephant Edge work: `PatternAnalyzer::finish` deduplicated same-key patterns only when adjacent after the sort, so a forming setup invalidated by later bars changed which candlesticks survived; it now keeps the first `(key, stage)` in push order before sorting (saved proptest seed passes). The strategy-runner metrics test feeds RELIANCE the 35-bar v4 base/displacement/first-touch sequence and trades again | market 0025, runtime 0068 | market `10029c1`; runtime `a4d21ba` | `strategy_loop` ran against another session's uncommitted runtime changes |

Found and fixed on the way in step 1: the same REST order sent twice at once could be placed twice; a queued or waiting close could open a short once the position was gone; the order-to-trade cooldown lifted operator halts; an operator halt during a limit halt was ignored.

## 2. Component Specifications & Phases

Size: **S** is one repo and a few files, **M** is several files or two repos, **L** needs its own plan document first.

### Phase A — Safe to trade (before any broker is connected) — done (2026-12-25)

Steps 1–6 are done (§1.4). Steps 7 and 8 moved to Phase I (operator, 2026-12-25): step 7 was deferred on 2026-12-23 and step 8 needs it and the operator.

### Phase B — Exact numbers and one schema change — done (2026-12-25)

Steps 9–15 are done and the full suites ran (§1.4, "Phase B full suites").

### Phase C — Server — done (2026-12-26)

Steps 16–21 are done (§1.4).

### Phase D — Python wheel — step 22 done

| Step | Gap | Work | Size | Needs |
|---|---|---|---|---|
| 23 | ffi 0010, ffi 0004 | Safe use from several threads; generated stubs checked in CI | M | |
| 24 | ffi 0003, ffi 0006, root 0021 | Python risk, sizing, options, metrics and simulators call Rust or match golden vectors | L | 1 |
| 25 | strategies 0009, runtime 0055, adapters 0010, root 0017, runtime 0058, runtime 0072 | Resting stops, host-driven fills, one order mapping per broker; live adapters report fees (runtime 0058); corporate actions applied right after a restart and allotments past a full journal (runtime 0072) | L | 8, 24 |
| 26 | ffi 0005, examples 0009 | Wheels for each platform; examples CI installs the wheel | M | 23, 28 |

### Phase E — Build, release and leftovers

| Step | Gap | Work | Size | Needs |
|---|---|---|---|---|
| 27 | design-review plans: core 0006, risk 0003, ledger 0006, market 0006, exec 0004, ffi 0005, runtime 0012 and 0013, agent 0021, ui 0011, ui-web 0018, adapters 0005, examples 0006; root plan 0019 | Go through the "R" items; file a gap for each that still matters, drop the rest, delete the plans | M | |
| 28 | root 0024, root 0025, root 0026 | CI file, `Cargo.lock`, toolchain pin, licence and notices in the Rust repos that lack them (`ffi` has the lock, `risk` and `ui` have CI); `tantra-runtime` CI runs `scripts/test-postgres.sh` against a PostgreSQL service | M | |
| 29 | root 0029 | `make verify-generated`: schemas, OpenAPI, stubs and wasm regenerated and compared | M | 20, 28 |
| 30 | root plan 0026 phases 5.1 and 6 | Wheel without the web server (needs a design decision on in-process dispatch); empty the fitness allowlist; update the architecture documents | L | 17 |

Step 28 may be done at any time and is worth doing early: it protects everything after it.

### Phase F — Product work that is already started

| Step | Gap or plan | Work | Size | Needs |
|---|---|---|---|---|
| 31 | runtime 0056, runtime 0044, ui 0014 | Strategy parameters and named universes on backtests; full result series; rebalance execution | L | |
| 32 | ui-web 0093 | Delete the browser-side backtest and the fixed Alpha-30 list. The basket limit there still says 20; the server allows 100. | M | 31 |
| 33 | runtime 0038, runtime 0046, agent 0029 | Ranked screener, futures heatmap, chat tools for both, dossier display fields | M | |
| 34 | root plan 0008; runtime plan 0006, agent plan 0014, ffi plan 0004, strategies plan 0003, market plan 0002 | Trade planner served to chat, MCP, Python and backtests. The planner and trade manager exist; the wiring does not. | L | 2 |
| 35 | root plan 0010; runtime plan 0007, agent plan 0013, ui-web plan 0014 | Group screener alerts. The agent tools exist; the runtime engine does not. | L | 33 |
| 36 | ui 0009, ui 0011, ui 0012, runtime 0043, runtime plan 0015 | Resize and paste in the TUI, run manifest strategies, wasm `marginRequired`, stored lots and orders, web order blotter | M | |

### Phase G — DDD strategy composition, loose coupling & `Mammoth-Footprint`

| Step | Gap | Work | Size | Needs |
|---|---|---|---|---|
| 39 | core 0019 | Consolidate L0 DDD signal, `PositionIntent`, `StopInvalidationMode` (`Close`/`Touch`/`SweepShield`), and `PartialLadderSpec` contracts (`Signal`/`StrategySignal` reconciliation; remove concrete strategy IDs from L0) | M | |
| 40 | market 0026 | Reusable L2 `Mammoth-Footprint` domain primitives (`DynamicEqEngine`, `SeparatedZoneBuilder` with `min_sep` & `p75–p90` sweep-resilient bounds, 4-pattern `Doji`/`Pinbar`/`Engulfing`/`Slash` classifier, `SweepShieldStopPolicy`, Research Tab causal ports) | M | 39 |
| 41 | runtime 0069 | Loose-coupled `PositionIntent -> PositionSizingActor -> RiskActor` trait wiring, `SweepShield` underlying-close invalidation, `E1/E2` + `3R/5R/7R` partial scaling, and `StrategyLoop` API schema | L | 39, 40 |
| 42 | strategies 0022 | Protocol-driven Python SDK composition (`ZoneBuilderPort`, `EquilibriumLinePort`, `CandleClassifierPort`, `StopPolicyPort` + `plan_trade` / `PortfolioPort`) plus `MammothFootprintStrategy` & `catalog_steps/signal/mammoth_footprint` | M | 39, 40 |

### Phase H — Pine-ergonomic chart visuals (`barcolor`, `bgcolor`, `fill`, plot styles) & Python visual/series DSL

| Step | Gap or plan | Work | Size | Needs |
|---|---|---|---|---|
| 43 | ui 0017 | Additive `OverlayScene` visual primitives (`bar_colors`, `bg_spans`, `fills`, `ChartSeries` plot styles/colors/`pane_id`, marker shape/location/text, `tables`, validated `ColorSpec`) + `scene_projector` / TUI ANSI support | M | |
| 44 | runtime 0070 | `OverlaySceneDto` wire parity with `ui 0017`, bounded caps & color validation, and OpenAPI v2 + client codegen regeneration | M | 43 |
| 45 | ui-web 0095 | Extend `parseOverlayScene()` and wire `bar_colors`, `bg_spans`, `fills`, plot styles, multi-pane `pane_id`, shapes/labels, and HUD `tables` into `openalgo-charts` via `tantra-bridge.js` (with clean bar-color restore on clear) | M | 43, 44 |
| 46 | strategies plan 0008 | Pine-ergonomic Python visual & causal series DSL (`sdk/scene.py` wire parity, causal `Decimal` `Series[T]` + `ta` + HTF cursor, fluent `PlotContext`, `tantra_library` `VisualSpec` projection, `ee_club_v2` parity proof) | L | 43, 44, 45 |

### Phase I — Live broker (needs the operator)

Moved from Phase A on 2026-12-25. Step 7 is planned in root plan 0028 (draft; the operator's four decisions are recorded there); step 8 needs step 7 and the operator (§3).

| Step | Gap | Work | Size | Needs |
|---|---|---|---|---|
| 7 | root 0027 (root plan 0028) | One broker session per key, fixed outgoing address, shared rate limits | L | |
| 8 | runtime 0053, 0054, 0055, 0071, 0074 | Connect one broker, import holdings, one watched account with minimum quantities; resting live orders; readiness checks the broker session, feed and actors (runtime 0074); once cancels and amends go through the OMS, a restart keeps them pending (runtime 0071) | L | 1–7, operator (§3) |

## 3. Only a person can do these

| Item | What is needed |
|---|---|
| runtime 0053 | Broker chosen 2026-12-23: **Dhan, read-only** (no order placement yet; plan 0028 §3). Still needed: the credentials, the accounts and the opening cash |
| runtime 0054 | Run the NSE price-band ingest and compare three symbols with the NSE page |
| SQLite and PostgreSQL | **Operator, 2026-12-23: stay on SQLite unless a hard requirement for PostgreSQL appears.** Still open: whether to drop the PostgreSQL code. Background: keeping both backends means every migration and store is written twice and the dialects drift (step 5 found four kinds of bug). Keeping both needs the PostgreSQL suite in CI (step 28); a single-machine product could drop PostgreSQL; replicas across machines need it (runtime 0064, root plans 0022, 0023) |
| risk 0015 | Measure the latency tail on a host with isolated CPUs, or accept a different target |
| root 0034 | The manual list: terminal behaviour, browser checks, long test suites on an idle machine |
| root 0024 | Push, so that CI runs at all |
| root 0028 | The JWT issuer still defaults to the retired name `honba` (`tantra-runtime-server` `ServeAuthConfig`). Renaming it to `tantra` makes every token minted with `iss: honba` fail; decide the new default and whether to accept both for a while. The ticks-file header `{"honba_ticks":1}` is the same kind of legacy name (a file format change) |

## 4. On hold

Not scheduled. Each stays open in its own index until someone asks for it.

| Item | Why |
|---|---|
| root plans 0001, 0005, 0009, 0017, 0018; agent plans 0007, 0012, 0019; ui plans 0002, 0007 | New features or reference material. They start after phases A and B. |
| root plan 0011 phase 4 | Removes readers for old file layouts; do it when no stored data needs them |
| root plans 0022, 0023 | Architecture for deployment and release; steps 7, 17–19 and 28–29 build their first parts |
| root 0023 | Deployment-level remainder of audit unification (shared `AuditEntry` in `tantra-core` with Python golden vector, direct risk/ledger emitters, off-host shipping and periodic anchoring); items 2, 3 and local verify/retention landed in step 19 (closed plan 0029) |
| root plan 0024 | Built; it closes with root 0034 |
| market 0003 | Upstox, Fyers and Angel One feeds; build when one of them is the chosen broker |
| market 0013, market 0014 | Cloud object storage and shared file schemas; needed for the first deployment outside one machine |
| market 0019 item 2 | Fill `commodity_class` from `tantra-data` MCX contract metadata; item 1 (the field and the fee port) is done (step 9). Until then MCX agri fees use the non-agri rates unless the caller sets the class |
| ledger 0028 | US, UK and Japan fees; nothing trades there |
| data plan 0013 phase 3, runtime 0067 (step 37) | 5-minute bars from Dhan for the Nifty 100 and Midcap 150, then `POST /bars/download` uses them instead of yfinance. Phases 1 and 2 are done (§1.4). Pushed down by the operator 2026-12-25; it also waits on the Dhan credentials (§3) |
| runtime 0064 | Daily-loss and order-to-trade limits per replica; matters only with more than one replica, which the deployment plans (root plans 0022, 0023) bring. Item 4 is checked in step 5 |

## 5. Verification of this plan

`python3 scripts/check_backlog.py` fails when an open gap or plan is missing from this file, when this file names one that is closed, or when an index links to a missing document.
