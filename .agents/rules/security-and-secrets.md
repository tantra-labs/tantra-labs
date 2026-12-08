---
paths: ["**/*.rs","**/*.py","**/*.ts","**/*.tsx","**/auth*/**"]
---
# Security & Secrets (binding)
## Auth & transport (fail closed)
1. Mount `auth_middleware` whenever ANY mechanism is configured (`config.auth.is_enabled()`: tokens_file OR jwt_secret OR jwt_rsa_key), never on tokens_file alone.
2. Non-loopback bind without auth fails startup unless an explicit, auditable insecure-override flag is passed.
3. CORS: no `*` origins on authenticated APIs; with auth, allow `AUTHORIZATION` alongside `CONTENT_TYPE`.
4. Trust `X-Forwarded-For`/`Forwarded` for rate-limiting/audit only when the peer IP is in a configured trusted-proxy CIDR allowlist.
## Tenancy & idempotency
1. User-scoped routes (`/profile`, `/portfolio`, `/ws/chat`, `/orders`, `/alerts`) extract `Caller`/`TokenInfo` and namespace by `(caller_id, workspace/resource)`; never key off unvalidated `?workspace=`.
2. BFF/Next.js routes (`/api/chat`, ...) forward the authenticated `Authorization` header (or signed session token).
3. Keyless `POST /orders` never gets a constant key: generate a UUID per placement or reject.
## Crypto & secrets
1. No hand-rolled SHA/HMAC/constant-time compare; use `sha2`, `hmac`, `subtle::ConstantTimeEq`, `jsonwebtoken`.
2. JWT validation always on: `validate_exp`, `validate_nbf`, `validate_aud`, `iss`, bounded `leeway`.
3. Credential structs (`BrokerCredentials`, `SessionTokens`, API secrets, passwords, TOTP seeds): manual redacted `Debug` (`[REDACTED]`), secrets skipped in serialization by default, `Zeroize`/`ZeroizeOnDrop`. Secrets come from env/keyrings/secret managers; never logged, committed or echoed in errors.
## Input & execution
1. Parameterized SQL only (`$1` SQLx/Postgres, `?` SQLite/DuckDB), even for `read_parquet('...')` paths.
2. No `eval()` (use AST interpreters); never interpolate untrusted prompts into generated Python/shell.
3. MCP/HTTP: explicit `reqwest` timeouts, TLS verification on (non-test), bounded payloads on MCP/SSE/JSON-RPC.
