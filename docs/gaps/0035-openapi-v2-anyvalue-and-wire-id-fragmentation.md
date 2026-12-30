# 0035 — OpenAPI v2 `AnyValue` schemas, `null` PathItems, and 3-way `InstrumentId` wire fragmentation

**Status**: open (2026-12-30)  
**Plan**: root [`0037`](../plans/0037-systematic-categorized-api-architecture.md)  
**Provider Repos**: `tantra-core`, `tantra-runtime` (consumers: `tantra-ffi`, `tantra-agent`, `tantra-ui`, `tantra-ui-web`, `tantra-data`, `tantra-examples`, `tantra-docs`)

## What's stubbed or hardcoded

1. **68.5% Untyped OpenAPI 3.1 Operations & Invalid `null` Method Keys**:
   - In `tantra-runtime/crates/tantra-runtime-server/schema/openapi.v2.json` (110 paths, 130 operations), **89 response schemas** and **25 request-body schemas** serialize as `{"title": "AnyValue"}` (including `POST /orders`, `POST /orders/basket`, `POST /backtests`, `GET /bars/{id}`, `GET /depth/{id}`, `GET /instruments/{id}`, `PUT /portfolios/{id}`, `POST /strategies`).
   - Every `PathItem` serializes `"get": null, "put": null, "post": null, "delete": null, "patch": null` for unused HTTP verbs instead of omitting `None` fields.
2. **Three Incompatible `InstrumentId` Wire Spellings**:
   - Canonical domain listing (`Plan 0033`): `"NSE:RELIANCE"` (or object `{"exchange": "NSE", "symbol": "RELIANCE"}`).
   - `tantra-runtime-api::market::parse_instrument_id` path segments (`/bars/{id}`, `/depth/{id}`): reversed dot notation `"RELIANCE.NSE"`.
   - `tantra-data` (`providers/instrument_master.py:60`) and `tantra-ui-web` (`tantra-runtime-client.ts:57`): suffixed `"NSE:RELIANCE-EQ"`.
3. **Conflicting Wire Version & Forked Domain Constants**:
   - `tantra-core/src/lib.rs:236-249` exports `SCHEMA_VERSION: u32 = 24`, `API_VERSION = "v1"`, `REST_API_VERSION = "v2"`.
   - `tantra-runtime-api/src/wire.rs:30-46` exports `SCHEMA_VERSION: &str = "4"` and `API_VERSION: &str = "v1"` (`ApiVersion::default()` stamps `"v1"`), redefines a 10-variant `InstrumentKind` incompatible with `tantra_core::InstrumentKind` (4 variants), aliases `pub type Order = OrderRequest`, omits `HttpMethod::Patch`, and omits `POST /orders/basket` from `WRITE_PATHS`.

## Why

Routes migrated onto `RouteTable` (`design 0006` R1) without mandatory `RouteMeta` request/response `schemars` hooks defaulted to `AnyValue`, forcing `tantra-ffi` (`tantra/client/__init__.py:255`) and `tantra-ui-web` to fall back to `Any` / manual dict casts. Path parsing for `/bars/{id}` kept legacy `SYMBOL.EXCHANGE` formatting after Plan 0033 standardized `EXCHANGE:SYMBOL`.

## How to close it

1. Enforce typed `RouteMeta { request_schema, response_schema }` across all `RouteTable` registrations in `tantra-runtime` (`runtime 0079`), add `skip_serializing_if = "Option::is_none"` on OpenAPI `PathItem` methods, and fail CI (`scripts/check_openapi_drift.py`) if any non-WS/non-MCP JSON operation emits `AnyValue` or `null` PathItem verbs.
2. Standardize on `EXCHANGE:SYMBOL` across all `/api/v2` path/query/body parameters, `tantra-data` (`data 0042`), and `tantra-ui-web` (`ui-web 0096`), accepting `SYMBOL.EXCHANGE` only via a deprecated parser shim during transition (`core 0025`, `runtime 0079`).
3. Unify `API_VERSION = "v2"`, align `SCHEMA_VERSION` naming (`DOMAIN_SCHEMA_VERSION` vs `WIRE_ENVELOPE_VERSION`), deduplicate `InstrumentKind` and `Order` read models (`core 0024, 0025`, `runtime 0079`), and regenerate all 5 downstream clients (`ffi 0018`, `agent 0032`, `ui 0019`, `ui-web 0096`, `docs 0008`).
