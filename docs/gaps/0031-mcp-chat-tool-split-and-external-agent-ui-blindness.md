# 0031 — Split-brain MCP vs Chat tool catalogs and external-agent blindness to the Research Tab

**Status**: open — L3 closed 2026-11-30 (tantra-agent plan 0022 + tantra-runtime plan 0014 B3: unified catalog, caller-scoped `/api/v2/mcp`, `publish_research_dossier` into the dossier store); remaining: `tantra-ui-web` gap 0089
**Provider / Owning Repos**: `tantra-agent` (gaps `0022`/`0023` closed 2026-11-30, see [index](../../tantra-agent/docs/gaps/README.md); follow-up [`0026`](../../tantra-agent/docs/gaps/0026-mcp-stdio-runtime-bridge.md)), `tantra-runtime` (gap `0041` closed 2026-11-30, see [index](../../tantra-runtime/docs/gaps/README.md); follow-up [`0045`](../../tantra-runtime/docs/gaps/0045-mcp-endpoint-and-dossier-follow-ups.md)), `tantra-ui-web` ([`docs/gaps/0089`](../../tantra-ui-web/docs/gaps/0089-workspace-bus-dossier-stream-and-acp-displayblock-bridge.md))
**Master Plan**: [`docs/plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md`](../plans/0024-autonomous-portfolio-aware-verifiable-research-platform.md)

## What's stubbed or fragmented

1. **Asymmetric tool surfaces**:
   - `tantra-agent-mcp` (`McpServer` for Claude/Gemini/Cursor/Zed) exposes 28 quant/job/library tools (`tantra_portfolio_optimize`, `tantra_walk_forward`, `tantra_price_derivatives`, `run_backtest`, `present_view`) **but zero portfolio, screener, quote, option-chain, F&O contract, fundamental, mutual-fund, or `trade_plan` tools**.
   - `tantra-agent-chat-tools` (in-process LLM) exposes 36 market/portfolio/screener/fundamental/loop tools **but lacks** two-tier MCP discovery (`tantra_search_tools`, `tantra_describe_tool`) and the MCP quantitative/statistical engines (`tantra_portfolio_optimize`, `tantra_multi_period_optimize`, `tantra_walk_forward`, `tantra_monte_carlo`, `tantra_price_derivatives`, `run_backtest`), while `strategy_suggest` remains a hardcoded stub (`tantra-agent` plan `0014`).
   - `tantra-agent-mcp/Cargo.toml` directly depends on `tantra-ledger-allocation` and `tantra-market-pricing`, violating Agent Tier Rules R1/R4.
2. **No live Research Tab bridge for external MCP or in-process DisplayBlocks**:
   - `mcp_stdio_server` runs as an isolated stdio process with no connection to `tantra-runtime`'s session/dossier store or `/api/v2/stream`, so external Claude/Gemini runs never populate the workstation **Research** tab.
   - `tantra-ui-web`'s `AgentPane.tsx` still calls `/api/chat` (`/ws/chat`) instead of `/api/v2/acp` and drops `DisplayBlock::{View, Table, MetricGrid, Chart, Alert}` on the floor; `WorkspaceBus` has no `ResearchDossier` channel.

## Why

`tantra-agent-mcp` and `tantra-agent-chat-tools` grew separately under Plans `0001`/`0007` and `0006`, and `AgentPane.tsx` predates ACP (`tantra-agent` Plan `0019`) and `ResearchDossier` persistence.

## How to close it

1. **L3A (`tantra-agent` gaps `0022`, `0023`)**: Unify both tool sets into a single port-backed `ToolCatalog` in `tantra-agent-core` with two-tier gateway discovery (`tantra_search_tools`/`tantra_describe_tool`), remove `tantra-ledger-allocation` and `tantra-market-pricing` from `tantra-agent-mcp/Cargo.toml`, delete duplicate sizing/fee math in `calc.rs`, and add `publish_research_dossier` + 4 specialist `AgentSpec`s.
2. **L3B (`tantra-runtime` gap `0041`)**: Mount authenticated `POST/GET /api/v2/mcp` (Streamable-HTTP/SSE) + thin `mcp_stdio_server --runtime-url` proxy, persist verified `ResearchDossier`s in SQLx (`/api/v2/research/dossiers`), and push `research_dossier` events over `/api/v2/stream`.
3. **L5B (`tantra-ui-web` gap `0089`)**: Migrate `AgentPane` to `/api/v2/acp`, render all `DisplayBlock` variants, and subscribe `WorkspaceBus` to `/api/v2/stream` `research_dossier` events so both in-process and external LLMs drive the center **Research** tab identically.
