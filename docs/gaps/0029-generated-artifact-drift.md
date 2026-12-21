# 0029 — Generated-artifact drift: duplicate schemas, committed WASM binaries, no regeneration check

**Status**: open (`tantra-core 0004` and `tantra-ui-web 0002`, `0084` closed; `tantra-ffi 0004`, `openapi.json`, WASM hash check & root `make verify-generated` remain)
**Filed**: 2026-11-23 — workspace design review (root plan 0021) · **Kind**: duplication · **Severity**: high
**Plan**: [0023](../plans/0023-build-ci-release-engineering.md)
**Checked against the code 2026-12-21**: The `domain_schema.json` copies in `tantra-core` and `tantra-ffi` differ today. `tantra-market/schema/openapi/openapi.json` has no reader and can be deleted. `make verify-generated` does not exist.

## What's stubbed or hardcoded

Generated files are committed in several repos and no cross-repo root step regenerates and compares all of them:

- Domain schema: `tantra-core/schema/domain/domain_schema.json` and `tantra-ffi/schema/domain_schema.json` already
  differ (`cmp` differs at byte 21); only ffi CI runs `cargo test -p tantra-ffi-codegen`.
- OpenAPI: `tantra-runtime/crates/tantra-runtime-api-rest/schema/openapi.v2.json` and `tantra-ffi/schema/openapi.json`
  are independent copies (see [0022](0022-canonical-openapi-and-generated-clients.md)).
- `tantra-ffi/python/tantra/{_tantra.pyi,__init__.pyi}`: `make codegen` is not followed by `git diff --exit-code`.
- WASM: duplicate `wasm/tantra-ui-web-wasm` crate was removed (`ui-web 0002` closed `2026-12-02`), leaving canonical `tantra-ui/crates/tantra-ui-api-wasm` built into `src/lib/wasm` + `public/wasm`, still without an automated root rebuild-and-hash drift check.

| Repo tracker / evidence | Severity | What it covers |
|---|---|---|
| core 0004 (closed `tantra-core` `7926c59`) | n/a | Wire-schema evolution gate — `tantra-core` now owns the generated `schema::domain_schema()` + `make schema-check`; `tantra-ffi-codegen` still builds its own copy (item 1 below) |
| [ffi 0004](../../tantra-ffi/docs/gaps/0004-stub-and-codegen-drift-gate.md) | high | Stub codegen and no drift gate |
| ~~[ui-web 0084](../../tantra-ui-web/docs/gaps/README.md#closed-gaps)~~ *(closed 2026-12-07, `d847793`)* | ~~n/a~~ | Wired `check:api-contract` (`codegen:api --check`) + lint/typecheck/tests in `tantra-ui-web/.github/workflows/ci.yml` |
| `tantra-ui-web/{public/wasm,src/lib/wasm}/tantra_ui_api_wasm_bg.wasm` | n/a | Committed browser WASM copies (pending CI build/hash gate) |

## Why

- Clients can compile against a schema the server no longer serves; the drift is already present for the domain schema.
- Committed `.wasm` binaries add history on rebuilds and can diverge from `tantra-ui-api-wasm` Rust source without an automated check.
- The class of failure the v2 API consolidation (design 0006) is meant to prevent returns through stale generated files.

## How to close it

1. `tantra-core` (owner): the single domain schema (with `compatibility/` history); `tantra-ffi` generates from it at
   build and stops committing a copy, or checks a pinned hash.
2. `tantra-runtime`: single OpenAPI per 0022; consumers read it.
3. `tantra-ui-web`: `check:api-contract` CI gate is **done** (`0084` ✅ `2026-12-07`); finish retiring committed `.wasm` binaries or verifying hash against `tantra-ui-api-wasm`.
4. Root: `make verify-generated` runs `tantra-codegen`, the runtime OpenAPI dump, `codegen:api --check` and the wasm
   build, then `git diff --exit-code`; wire it into the reusable workflow from [0024](0024-no-ci-for-rust-repos.md).
5. Each consumer adds a golden test `schema hash == pinned hash`.

**Verification**: CI job fails on any regeneration diff; seed a one-field change in core and confirm ffi and ui-web
checks fail until regenerated; `cmp` of core and ffi schemas passes.

## Related

- Root plan 0019 P4.6; [0022](0022-canonical-openapi-and-generated-clients.md); [0024](0024-no-ci-for-rust-repos.md).
