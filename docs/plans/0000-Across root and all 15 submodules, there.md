Baseline audit across root and 15 submodules: **65 plan files** and **158 open gap files**. Two agents run in parallel with no overlapping edits, honoring the `L0 -> L6` DAG, one Rust workspace at a time (LTO RAM limit, [HANDOFF](../../.agents/HANDOFF.md)) and OpenAPI/WASM lineage.

- **Agent A (Rust plane)**: `tantra-core/risk/ledger/market/exec/agent/runtime/ffi/ui`; owns `Cargo.toml`, cargo builds, `openapi.v2.json`, WASM, wheel.
- **Agent B (Python/Web/Docs/root CI)**: all non-gated Waves 1-3 done (2026-12-07, 41+ gaps closed); only upstream-gated Wave 4 items remain.

## Waves

### Wave 1 (L0-L1)
- Agent A: [core](../../tantra-core/docs/gaps) `0006`-`0014` implemented in-repo (schema v13-v18; downstream consumer migration remains); ledger `0027` sl. 1-2 `18fb197`, `0016` C `225b452`, `0018` C `4a38652`.
- Agent A: [risk](../../tantra-risk/docs/gaps) `0009`, `0011`-`0016`; [ledger](../../tantra-ledger/docs/gaps) `0015`-`0016`, `0018`-`0022`, `0025`-`0027`; plan `0026` Ph 0-1.
- Agent B: done (non-gated).
- Keep Agent A on one Rust workspace at a time; freeze core first.

### Wave 2 (L2/L3A)
- Agent A: [market](../../tantra-market/docs/gaps) `0003`, `0011`-`0015`, `0019`-`0021`; [exec](../../tantra-exec/docs/gaps) `0006`, `0008`-`0011`, `0014`, `0016`-`0017`.
- Agent A: [agent](../../tantra-agent/docs/gaps) `0013`-`0014`, `0016`-`0021`, `0024`-`0025`, `0027`-`0028`; plan `0026` Ph 2-3.
- Agent B: done (non-gated).

### Wave 3 (runtime split)
- Agent A: [runtime](../../tantra-runtime/docs/gaps) `0018`-`0019`, `0021`-`0026`, `0029`, `0031`-`0038`, `0043`-`0044`, `0046`-`0047`, `0049`, `0053`-`0056`; plan `0026` Ph 4; root plan `0022`.
- Agent B: done (non-gated).
- **Sync checkpoint**: Agent A commits canonical `openapi.v2.json` from `tantra-runtime` before Wave 4.

### Wave 4 (FFI/TUI/WASM vs downstream consumers)
- Agent A: [ffi](../../tantra-ffi/docs/gaps) `0003`-`0008`, `0010`-`0011`, `0015`; [ui](../../tantra-ui/docs/gaps) `0009`-`0015`; plan `0026` Ph 5.
- Agent B (all upstream-gated): adapters `0010` (golden vectors); strategies `0009` (runtime `0055` + ffi); examples `0009` (CI wheel install).
- Agent B: ui-web `0088` (root `0033` manual verification), `0093` (runtime `0056` + ui `0015`); regenerate TS/Python/docs stubs after schema/wheel freeze.
- Agent B root CI Rust items: root gaps `0024`, `0025`, `0026`, `0028`.

### Wave 5 (single writer: Agent A, one repo at a time)
- Run manual checklist `docs/gaps/0033`; retire implemented plans `0012`, `0015`, `0016`, `0020` once browser smoke lands.
- Clean `docs/plans/README.md`, `docs/gaps/README.md` (drop stale open `0015` row), `docs/task-list-tracks-and-phases.md`, `.agents/HANDOFF.md`.

## Guardrails
1. Never schedule both agents in the same submodule in the same wave.
2. Neither touches root indexes, `Makefile` or `HANDOFF.md` in Waves 1-4.
3. Only Agent A edits `tantra-core`, `openapi.v2.json`, `tantra-ffi`, `tantra-ui-wasm`; Agent B regenerates downstream artifacts at Wave 4.
4. Rust parallelism only for independent same-tier siblings after core freeze; never build `tantra-runtime` + `tantra-ffi` together.
