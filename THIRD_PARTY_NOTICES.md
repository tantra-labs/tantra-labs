# Third-Party Notices & Attribution

Tantra Labs is a **non-commercial** open-source algorithmic trading and quantitative research ecosystem. We acknowledge and attribute the open-source projects and community works whose designs, algorithms, or schemas inspired components of this workspace.

## 1. Architectural & Algorithmic Inspirations

| Component / Source | Upstream Project | Upstream License | Tantra Usage & Scope |
|---|---|---|---|
| Declarative `Strategy` / `Parameter` ergonomics & validation metrics | [Jesse](https://github.com/jesse-ai/jesse) | MIT | Strategy authoring ergonomics in `tantra-strategies` & `tantra-ffi` |
| Actor core, clock injection, research-live parity, double-entry FIFO ledger | [NautilusTrader](https://github.com/nautechsystems/nautilus_trader) | LGPL-3.0-or-later (design inspiration only; Tantra Rust crates are independent AGPL-3.0-or-later implementations) | Event-loop & OMS state-machine design |
| Data / Alpha / Portfolio / Execution / Risk model separation | QuantDinger & QuantConnect Lean | Apache-2.0 | Modular separation in `tantra-strategies` & `tantra-runtime` |
| Streaming indicator definitions, TWAP/VWAP/Iceberg slicers, genetic rules | [StockSharp](https://github.com/StockSharp/StockSharp) | Apache-2.0 | Indicator bank (`tantra-market-indicators`) & slicers (`tantra-exec-slicer`) |
| Untrusted AI closed `Decision` grammar & SHA-256 prompt replay | [NoFX](https://github.com/NoFxAiOS/nofx) | AGPL-3.0 | Closed `Decision` grammar & replay audit (`tantra-core`, `tantra-agent`) |
| Context-aware strategy cache | WonderTrader | MIT | Per-strategy cache pattern |

## 2. Non-Commercial (CC BY-NC-SA) Indicator Attributions

Selected quantitative indicator formulas and experimental trading system concepts in `tantra-strategies` and `tantra-market-indicators` (explicitly marked in `tantra-strategies` library manifests with `provenance` and `license` fields) derive from community scripts and educational publications licensed under **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 / 3.0 (CC BY-NC-SA)**:

- Any component carrying `CC-BY-NC-SA` provenance is restricted to **non-commercial** use and ShareAlike obligations in accordance with the original author's terms.
- See per-strategy/indicator `manifest.json` metadata in `tantra-strategies` for individual author credits and source URLs.

## 3. Direct Crate & Package Dependencies

All Rust crate licenses are checked against `deny.toml` via `cargo deny check`. Python and Node.js dependencies are tracked via `requirements-lock.txt`, `uv.lock`, and `tantra-ui-web/package-lock.json`, and audited in CI (`pip-licenses` / `license-checker`).
