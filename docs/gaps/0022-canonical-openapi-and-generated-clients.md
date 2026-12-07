# 0022 — One canonical OpenAPI document and generated Rust/Python/TS clients

**Status**: open (`tantra-examples 0011` and `tantra-docs 0004` closed; `tantra-runtime 0023`, `tantra-ffi 0004`, `tantra-market`, and Wave 4 client/doc re-sync remain)
**Filed**: 2026-11-23 — workspace design review (root plan 0021) · **Kind**: duplication · **Severity**: medium
**Plan**: [0021](../plans/0021-workspace-design-review-2026-11.md)

## What's stubbed or hardcoded

Multiple committed OpenAPI documents and hand-written HTTP clients still exist across Rust crates and codegen:

- `tantra-runtime/crates/tantra-runtime-api-rest/schema/openapi.v2.json` (should be canonical).
- `tantra-ffi/schema/openapi.json` (independent copy; ffi codegen input).
- `tantra-market/schema/openapi/openapi.json` (extra copy).
- Clients: `tantra-runtime-client`, `tantra-agent-mcp/src/library_http.rs`, `tantra-tui` reqwest,
  `tantra-ffi/crates/tantra-ffi-codegen/src/lib.rs:161`, plus the TS `src/lib/api-schema.d.ts` in `tantra-ui-web`.
- Inside the runtime itself there are three route inventories (`ENDPOINTS`, `RouteTable`, hand-built OpenAPI).

| Repo tracker / evidence | Severity | What it covers |
|---|---|---|
| [runtime 0023](../../tantra-runtime/docs/gaps/0023-single-route-inventory.md) | medium | Three parallel route inventories and a stale capability manifest |
| [ffi 0004](../../tantra-ffi/docs/gaps/0004-stub-and-codegen-drift-gate.md) | high | Hand-written stub codegen, no drift gate |
| ~~[examples 0011](../../tantra-examples/docs/gaps/README.md#closed-gaps)~~ *(closed 2026-12-07, `3620c9a`)* | ~~medium~~ | Deleted duplicate `provision/openapi.json`, added schema drift test & declared `provision` extra |
| ~~[docs 0004](../../tantra-docs/docs/gaps/README.md#closed-gaps)~~ *(closed 2026-12-06, `e7e8458`)* | ~~medium~~ | `scripts/gen_api_reference.py --check` syncs `openapi.v2.json` and regenerates `api-reference.md` in CI |
| `tantra-market/schema/openapi/openapi.json` | n/a | Fourth copy, no owner |

## Why

- A stale copy regenerates wrong Python or TS types; clients then compile against a contract the server no longer serves.
- Two Rust HTTP clients disagree on error mapping, so the same failure is retried by one and surfaced by the other.
- The v2 consolidation in design 0006 is only as good as the one document that describes it.

## How to close it

1. `tantra-runtime` (owner): derive the OpenAPI document from the single route inventory (runtime 0023) and
   publish it as the only committed schema (`openapi.v2.json`); `tantra-market` deletes its copy
   (`tantra-examples` deleted its copy in `0011` ✅).
2. `tantra-ffi`: codegen reads the runtime document (no local copy); make `tantra-ffi-codegen` output deterministic.
3. `tantra-runtime-client` becomes the only Rust HTTP client; `library_http.rs` and the TUI migrate to it.
4. `tantra-ui-web`: `codegen:api` reads the runtime document (`api-schema.d.ts` re-synced in Wave 4);
   `tantra-docs` API reference generator is **done** (`0004` ✅, re-runs against frozen `openapi.v2.json` in Wave 4).
5. CI byte-diff: regenerate and `git diff --exit-code` in runtime, ffi, ui-web (see [0029](0029-generated-artifact-drift.md)).

**Verification**: runtime `tests/openapi_conformance.rs` runs in CI; a consumer test asserts `sha256(openapi)` equals
the pinned hash; Python and TS contract tests exercise one generated client against a running runtime.

## Related

- Design [0006](../design/0006-runtime-api-surface.md) (R3 clients landed; this gap closes the document-copy residue).
- [0029](0029-generated-artifact-drift.md) (drift gates) and ffi plan [0005](../../tantra-ffi/docs/plans/0005-design-review-2026-11.md).
