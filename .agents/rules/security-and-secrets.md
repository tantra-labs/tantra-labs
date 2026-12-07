# Rule: Security, Auth & Secrets Hygiene (binding)
Binding for every orchestrator, subagent and PR in all `tantra-labs` repos.

## 1. Auth & transport (fail closed)
1. Mount `auth_middleware` whenever **any** mechanism is configured (`tokens_file` OR `jwt_secret` OR `jwt_rsa_key`, i.e. `config.auth.is_enabled()`), never on `tokens_file` alone.
2. Binding to a non-loopback address without auth fails startup unless an explicit, auditable insecure-override flag is passed.
3. CORS: no `*` origins on authenticated APIs; with auth enabled, allow `AUTHORIZATION` alongside `CONTENT_TYPE`.
4. Trust `X-Forwarded-For`/`Forwarded` for rate-limiting/audit only when the peer IP is in a configured trusted-proxy CIDR allowlist.

## 2. Tenant isolation & idempotency
1. User-scoped routes (`/profile`, `/portfolio`, `/ws/chat`, `/orders`, `/alerts`) extract `Caller`/`TokenInfo` and namespace sessions/documents by `(caller_id, workspace/resource)`; never key off unvalidated `?workspace=`.
2. BFF/Next.js routes (`/api/chat`, …) forward the authenticated `Authorization` header (or signed session token) to backend REST/WS.
3. Keyless `POST /orders` never gets a constant key (e.g. `"rest"`): generate a UUID per placement or reject.

## 3. Crypto & secrets
1. No hand-rolled SHA/HMAC/constant-time compare; use `sha2`, `hmac`, `subtle::ConstantTimeEq`, `jsonwebtoken`.
2. JWT validation always on: `validate_exp`, `validate_nbf`, `validate_aud`, `iss`, bounded `leeway`.
3. Credential-holding structs (`BrokerCredentials`, `SessionTokens`, API secrets, passwords, TOTP seeds) have manual redacted `Debug` (`[REDACTED]`), skip secrets in serialization by default, and derive `Zeroize`/`ZeroizeOnDrop`. Secrets come from env vars/keyrings/secret managers; never logged, committed or echoed in errors.

## 4. Input & execution safety
1. Parameterized SQL only (`$1` SQLx/Postgres, `?` SQLite/DuckDB), even for `read_parquet('...')` paths.
2. No `eval()` (use AST interpreters); never interpolate untrusted prompts into generated Python/shell.
3. MCP/HTTP: explicit `reqwest` timeouts, TLS verification on (non-test builds), bounded payloads on MCP/SSE/JSON-RPC transports.
