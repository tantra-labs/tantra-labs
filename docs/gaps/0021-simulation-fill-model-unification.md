# 0021 — Simulation and fill-model unification across Rust and Python research harnesses

**Status**: open (`tantra-strategies 0018` and `tantra-examples 0012` closed; `tantra-exec-paper`, `tantra-ffi`, `tantra-strategies 0009`, and golden vector replay remain)
**Filed**: 2026-11-23 — workspace design review (root plan 0021) · **Kind**: duplication · **Severity**: high
**Plan**: [0021](../plans/0021-workspace-design-review-2026-11.md)

## What's stubbed or hardcoded

There are multiple fill/simulation paths across Rust (`tantra-exec-paper` vs `tantra-runtime-backtest/src/sim/*`)
and the `tantra-ffi` Python wheel (`tantra/backtest/{simulated,l2_sim}.py`). `tantra-strategies` (`0018`) now
models tick rounding, statutory/brokerage costs, and slippage in `SimulatedContext`, and `tantra-examples` (`0012`)
converted `backtest.py` fills/orders to `Decimal` and delegated India delivery costs to the wheel, but private
Python simulation still diverges from `tantra-exec-paper` for stops/brackets and full host parity.

| Repo tracker / evidence | Severity | What it covers |
|---|---|---|
| ~~[strategies 0018](../../tantra-strategies/docs/gaps/README.md#closed-gaps)~~ *(closed 2026-12-06, `bda1ef0`)* | ~~medium~~ | `SimulatedContext` tick rounding, statutory/brokerage `fill_cost_fn`, and slippage added |
| ~~[examples 0012](../../tantra-examples/docs/gaps/README.md#closed-gaps)~~ *(closed 2026-12-07, `3620c9a`)* | ~~medium~~ | `backtest.py` fills/orders converted to `Decimal` and India costs delegated to wheel |
| [strategies 0009](../../tantra-strategies/docs/gaps/0009-live-context-parity.md) | high | Private simulator breaks research/live parity (Wave 4 pending `tantra-exec-paper` + `tantra-runtime` `0055`) |
| `tantra-ffi/python/tantra/backtest/{simulated,l2_sim}.py` | n/a | Wheel-side Python simulators (see ffi design-review plan [0005](../../tantra-ffi/docs/plans/0005-design-review-2026-11.md)) |

## Why

- A strategy validated in a Python-local simulator without the Rust `PaperExchange` matching rules can diverge
  from paper/live fills on resting stops, brackets, and partial fills.
- Every fill-semantic fix (partial fills, tick size, STT/charges) must still be maintained in Rust and the wheel
  until Python wrappers delegate directly to `PaperExchange`.

## How to close it

1. `tantra-exec` (owner): finish 0019 P2.1 so `tantra-exec-paper` is the single Rust matching engine;
   document its fill semantics (limit/market/stop, tick rounding, fee schedule hook, slippage model).
2. `tantra-ffi`: expose `PaperExchange` through the wheel; make `tantra.backtest.simulated` and `l2_sim`
   thin delegates, removing the Python re-implementation.
3. `tantra-strategies`: `0018` **done** (`2026-12-06`); wrap wheel `PaperExchange` to close `0009` in Wave 4.
4. `tantra-examples`: `0012` **done** (`2026-12-07`); retire remaining harness runner mirror (`plan 0006 R2`) in Wave 4.
5. Publish a golden order-tape to fills vector set (JSON) in `tantra-exec/tests`; Rust and Python harnesses both
   replay it and must produce byte-identical fills.

**Verification**: golden tape parity tests in `tantra-exec` and `tantra-ffi` (pytest); hypothesis test that
Python harness fills equal wheel fills; `make prod` plus targeted `cargo test -p tantra-exec-paper --profile prod`.

## Related

- Extends root plan 0019 P2.1 (Rust clone only).
- 0014 (closed) (shared position model) and 0015 (closed) (single-source quant math).
