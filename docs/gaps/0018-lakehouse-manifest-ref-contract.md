# 0018 — Lakehouse manifest/ref contract

**Status**: open (`tantra-data` gaps `0027`, `0028`, `0029`, `0032` & `tantra-strategies` `0015` closed; `tantra-market` `0014`, `tantra-core` `0010` & cross-language fixtures remain)
**Filed**: 2026-11-23 — workspace design review (root plan 0021) · **Kind**: design-flaw · **Severity**: critical
**Plan**: [0021](../plans/0021-workspace-design-review-2026-11.md)

## What's stubbed or hardcoded

Lakehouse v3 (see `../design/0004-data-catalog-lakehouse-layout.md` and [the snapshot commit contract](../../tantra-data/docs/design/lakehouse-v3-snapshot-contract.md)) is written by two independent implementations, Rust (`tantra-market-store` `lakehouse.rs:153`, `manifest.rs`) and Python (`tantra-data` `lakehouse_v3.py`, `manifest_store.py`, `parquet_catalog.py`), with a wheel reader in `tantra-ffi/python/tantra/{store,coverage}.py`. Canonical JSON and key ordering must be byte-identical across languages for hashes, and inline Decimal wire scale is not pinned.

| Repo tracker | Severity | What it covers |
|---|---|---|
| ~~[tantra-data 0027](../../tantra-data/docs/gaps/README.md#closed-gaps)~~ *(closed 2026-11-25)* | critical | Snapshot-merge commits, `entries_replace_only`, `tantra-catalog repair`, [snapshot contract](../../tantra-data/docs/design/lakehouse-v3-snapshot-contract.md) |
| ~~[tantra-data 0028](../../tantra-data/docs/gaps/README.md#closed-gaps)~~ *(closed 2026-12-06)* | high | `catalog_lock` (`flock`), `expect_head` CAS / `commit_with_rebase`, fsync ordering, immutable tags |
| ~~[tantra-data 0029](../../tantra-data/docs/gaps/README.md#closed-gaps)~~ *(closed 2026-12-06)* | high | `gc` parent-chain retention (`--keep-last`/`--older-than`), 24h grace, `catalog_lock`, dry-run default (`--apply`) |
| ~~[tantra-data 0032](../../tantra-data/docs/gaps/README.md#closed-gaps)~~ *(closed 2026-12-06)* | medium | Verified CAS reads (`CasCorruptError`), dedup size+hash repair + fsync, commit existence check, `verify --deep` |
| ~~[tantra-strategies 0015](../../tantra-strategies/docs/gaps/README.md#closed-gaps)~~ *(closed 2026-12-06, `bda1ef0`)* | medium | Promotion evidence (`code_digest`, `params_digest`, `data_snapshot`, `result_digest`, `verify_promotion_evidence()`) |
| [tantra-market 0014](../../tantra-market/docs/gaps/0014-lakehouse-writer-ref-cas.md) | high | Two writers, no lock, non-CAS ref update, TOCTOU part naming |
| [tantra-core 0010](../../tantra-core/docs/gaps/0010-decimal-wire-scale-pinning.md) | medium | Decimal wire scale not pinned |

## Why

Two concurrent writers (Rust ingest and Python bridge) can overwrite each other's ref update. A manifest hashed by Python and by Rust can differ by key ordering or decimal scale, so promotion evidence stops verifying.

## How to close it

1. Specify the ref-update protocol in `../design/0004-data-catalog-lakehouse-layout.md`: single-writer lock plus atomic CAS on refs, part names allocated atomically, canonical JSON and pinned decimal scale.
2. ~~`tantra-data`: snapshot-merge (0027), CAS/lock (0028), gc reachability/grace (0029), and CAS verification/durability (0032)~~ — **Done 2026-12-06**.
3. `tantra-market`: Rust writer uses the same snapshot, CAS and lock protocol (0014).
4. ~~`tantra-strategies`: promotion evidence is a verified full digest (0015)~~ — **Done 2026-12-06 (`bda1ef0`)**.
5. `tantra-core`: pin Decimal wire scale (0010).
6. Shared byte-compat fixtures: golden manifests and trees written by Rust and read by Python and vice versa, plus a concurrent-writer test.

**Verification**: golden manifest fixtures in both `tantra-market` and `tantra-data` CI; concurrency tests (two writers, gc during write); `pytest -q`; `cargo test -p tantra-market-store --profile prod`.

## Related

- Root plan [0021](../plans/0021-workspace-design-review-2026-11.md); overlaps 0019 P2.3 (Repository protocols only) and design [0004](../design/0004-data-catalog-lakehouse-layout.md).
- Other root gaps: 0014 (closed), [0019](0019-calendar-instrument-master-corporate-actions-sources.md).
