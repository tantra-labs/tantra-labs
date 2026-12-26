# 0028 — Configuration contract: no central registry; legacy `HONBA_`, `QUANTCEPT_`, `VYAAPAAR_` env names

**Status**: open
**Filed**: 2026-11-23 — workspace design review (root plan 0021) · **Kind**: deployment · **Severity**: medium
**Plan**: [0022](../plans/0022-future-deployment-architecture.md)
**Checked against the code 2026-12-25**: Old names retired (root plan 0027 step 17): the `HONBA_` credential alias is gone (exec `05bd08b`); `QUANTCEPT_LOG_LEVEL` (ui `40984c2`) and `VYAAPAAR_SIM_BACKEND` (ffi `47f0739`, now `TANTRA_SIM_BACKEND`) are read only when the `TANTRA_` name is unset, with a deprecation warning. `HONBA_DATASET_MANIFEST_V1` in `tantra-agent-research` is a hash domain tag, not an env name, and stays (changing it would change every manifest hash). Registry done 2026-12-25 (core `bcaa85e`): `tantra_core::settings` + generated `tantra-core/docs/config-reference.md`; `scripts/check_config_registry.py` (CI) rejects any unregistered `TANTRA_*` name. Step 4 done 2026-12-25: state dirs under `TANTRA_HOME` (runtime `4bbcd00`, ui `7e015ae`) and `tantra-runtime/docs/reference/server-config.md` (bind, CORS, JWT; no OTLP setting exists, runtime 0022). Left, for the operator (plan 0027 §3): the JWT issuer default `honba` and the `honba_ticks` ticks-file header.

## What's stubbed or hardcoded

The config surface is spread across Rust crates and `tantra-ffi` with no central registry yet; **all Agent B Python/Web source (`tantra-data`, `tantra-adapters`, `tantra-strategies`, `tantra-examples`, `tantra-ui-web`, `tantra-docs`) is clean of legacy `HONBA_`/`QUANTCEPT_`/`VYAAPAAR_` env vars and `NEXT_PUBLIC_TANTRA_RUNTIME_URL` build-time baking as of 2026-12-07**:

- `HONBA_ENV` and `HONBA_SEBI_COMPLIANCE` (`tantra-agent/crates/tantra-agent-mcp/src/frontier.rs`): a compliance
  switch under a retired brand.
- `QUANTCEPT_LOG_LEVEL` (`tantra-cli/src/args.rs`): third brand, alias of `TANTRA_LOG_LEVEL`.
- `VYAAPAAR_SIM_BACKEND` (`tantra-ffi/python/tantra/backtest/simulated.py`).
- `TANTRA_DATA_DIR` is read independently in Python (`mutual_funds.py:126`) and Rust (`runtime-backtest/calendar.rs`).
- State locations come from three mechanisms (`TANTRA_HOME`, `TANTRA_JOBS_PATH`, positional `data_dir`); defaults are
  cwd-relative (`data/journals`, `data/profiles`, `data/portfolios`).
- No env contract for JWT secret/RSA key, broker credentials, bind address, CORS, OTLP endpoint or `RUST_LOG`.

| Repo tracker / evidence | Severity | What it covers |
|---|---|---|
| [exec 0012](../../tantra-exec/docs/gaps/README.md#closed-gaps) | medium | Legacy `HONBA_*` credential env names, no vault/file backend |
| [ffi plan 0005 R2](../../tantra-ffi/docs/plans/0005-design-review-2026-11.md) | medium | Wheel-side env and config handling (`VYAAPAAR_SIM_BACKEND`, etc.) |
| `tantra-agent/crates/tantra-agent-mcp/src/frontier.rs` | n/a | `HONBA_SEBI_COMPLIANCE`, `HONBA_ENV` |
| `tantra-cli/src/args.rs` | n/a | `QUANTCEPT_LOG_LEVEL` |

## Why

- A compliance toggle with a retired brand is easy to miss in a container environment; operators cannot enumerate
  what they must set.
- Naming rule: `.agents/rules/coding-and-ddd.md` §3 forbids new `honba`/`vyapaar` identifiers and requires migrating
  legacy ones.
- Without a single settings object, the same setting resolves differently per process (cwd-relative paths, duplicate readers).

## How to close it

1. `tantra-core` (owner): central env/setting registry (names, type, default, secret flag) and a naming convention;
   generate `docs/config-reference.md` from it.
2. Each remaining Rust/FFI repo renames its legacy variables with a deprecation shim (read old name, warn once, then delete):
   agent-mcp, tantra-ui, ffi, exec (exec 0012). (`tantra-examples`, `tantra-strategies`, `tantra-adapters`, `tantra-data`, and `tantra-ui-web` done ✅ 2026-12-07.)
3. Add `TANTRA_*` env overlays to adapters and data (`adapters 0015`, `data config.py` done ✅); share central reader through the wheel once `tantra-core` registry lands.
4. Runtime/ui: make data and state dirs absolute and configurable from one root; document bind, CORS, JWT and OTLP settings.
5. ~~Web: runtime URL resolved at request time, not build time~~ — **Done 2026-12-07** (`tantra-ui-web 0082`).
6. ~~CI rg-guard rejecting any new non-`TANTRA_` env name~~ — **Done** (`.github/workflows/ci.yml` `hygiene-and-policy`).

**Verification**: guard test in `make verify-architecture` (0019 P4.6); a test that every registry entry is
documented; deprecation-shim tests asserting old and new names resolve identically.

## Related

- Plan 0019 P0 honba-to-tantra renames (source symbols); this gap covers env/runtime config contract.
- [0027](0027-live-broker-session-gateway-and-static-egress.md), 0011 (closed 2026-12-03: `TANTRA_{BROKER}_*` credential env with `_FILE` in `tantra-exec-auth` and `tantra-adapters`).
